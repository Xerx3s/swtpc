import pytest
from django.contrib.auth.models import User

TUR = {
    "flocculant": "Moringa",
    "initial_pH": 8.2,
    "initial_EC": 450,
    "initial_turbidity": 130,
    "floc_concentration": 20,
    "floc_saline_Molarity": 0.3,
    "floc_dose": 200,
    "floc_cactus_share": 0,
    "stirring_speed_coagulation_phase": 100,
    "duration_coagulation_phase": 1,
    "stirring_speed_flocculation_phase": 20,
    "duration_flocculation_phase": 15,
    "duration_sedimentation_phase": 45,
}
BSF = {
    "diameter": 40,
    "material_height": 50,
    "mean_grain_diameter": 0.2,
    "mean_flow": 20,
    "mean_pause": 12,
    "time_schmutzdecke": 14,
    "initial_turbidity": 30,
}
AAA = {
    "concentration": 8,
    "contact_time": 60,
    "concentration_chloride": 0,
    "concentration_sulfate": 0,
    "concentration_bicarbonate": 0,
    "concentration_hydrogen_phosphate": 0,
    "concentration_arsenic": 0,
}


def post(client, url, data):
    return client.post(url, data, content_type="application/json")


def ranges(data):
    return {f"{k}_min": v * 0.9 for k, v in data.items()} | {f"{k}_max": v * 1.1 + 1 for k, v in data.items()}


@pytest.mark.parametrize(
    ("url", "data", "output"),
    [
        ("/tur/", TUR, "final_turbidity"),
        ("/ec/", TUR, "final_EC"),
        ("/ph/", TUR, "final_pH"),
        ("/bsf/", BSF, "final_turbidity"),
    ],
)
def test_predict(client, url, data, output):
    response = post(client, url, data)
    assert response.status_code == 200, response.json()
    assert isinstance(response.json()[output], float)


def test_missing_and_invalid_inputs_are_reported(client):
    response = post(client, "/bsf/", {"diameter": "abc"})
    assert response.status_code == 400
    assert response.json().keys() == BSF.keys()
    assert post(client, "/ec/", TUR | {"floc_concentration": 0}).status_code == 400


def test_visitors_cannot_replace_the_stored_model(client, monkeypatch):
    def fail(*args):
        raise AssertionError("model was saved")

    monkeypatch.setattr("prediction.model_store.PredictionModel.save", fail)
    assert post(client, "/bsf/", BSF | {"load_pipe": False, "print_assessment": True}).status_code == 200


@pytest.mark.parametrize(
    ("pred_type", "output"), [("tur", "final_turbidity"), ("ec", "final_EC"), ("ph", "final_pH")]
)
def test_optimize_flocculation(client, pred_type, output):
    numbers = {k: v for k, v in TUR.items() if k != "flocculant"}
    response = post(client, "/opt_tur/", ranges(numbers) | {"pred_type": pred_type, "flocculant": "Moringa"})
    assert response.status_code == 200, response.json()
    assert response.json()[output] >= 0


def test_optimize_bsf_uses_the_whole_grain_size_range(client, monkeypatch):
    seen = {}

    def fake(model, bounds):
        seen.update(bounds)
        return 0.0, {}

    monkeypatch.setattr("bsf_concept.views.minimize", fake)
    data = ranges(BSF) | {"mean_grain_diameter_min": 0.15, "mean_grain_diameter_max": 0.3}
    assert post(client, "/opt_bsf/", data).status_code == 200
    assert seen["mean_grain_diameter"] == (0.15, 0.3)


def test_optimize_rejects_swapped_bounds(client):
    response = post(client, "/opt_bsf/", ranges(BSF) | {"diameter_min": 50, "diameter_max": 20})
    assert response.status_code == 400


def test_lists_and_bounds(client, research_data):
    assert client.get("/floc/").json() == [["Moringa", "Moringa"], ["Kaktus", "Kaktus"]]
    assert client.get("/sw/").json()[0] == ["model suspension", "model suspension"]
    assert client.get("/floc_bounds/").json()["floc_concentration"] == [20, 20.1]
    assert client.get("/bsf_bounds/").json().keys() == BSF.keys()


def test_alumina(client, alumina_data):
    pure = post(client, "/aaa/", AAA).json()["coverage"]
    assert pure == pytest.approx(0.01 * 60 * 8, rel=0.05)
    assert post(client, "/aaa/", AAA | {"concentration": 500}).json()["coverage"] == "ERROR"


@pytest.mark.parametrize(
    ("ions", "factor"),
    [
        ({"chloride": 10}, 0.99),  # measured
        ({"chloride": 55}, 0.945),  # halfway between 10 and 100 mg/l
        ({"chloride": 5}, 0.995),  # no gap because of the arsenic rows
        ({"arsenic": 0.3}, 0.87),
        ({"arsenic": 0.1, "sulfate": 100}, 0.92 * 0.8),
        ({"chloride": 900}, 0.9),  # above the research data
    ],
)
def test_alumina_with_competing_ions(client, alumina_data, ions, factor):
    pure = post(client, "/aaa/", AAA).json()["coverage"]
    inputs = AAA | {f"concentration_{ion}": value for ion, value in ions.items()}
    assert post(client, "/aaa/", inputs).json()["coverage"] == pytest.approx(pure * factor)


def test_research_data_is_public_but_protected(client, research_data):
    assert client.get("/flocdata/").json()["count"] == 80
    assert client.get("/bsfdata/").status_code == 200
    assert client.delete(client.get("/flocdata/").json()["results"][0]["url"]).status_code == 403
    assert client.get("/users/").status_code == 403


def test_only_admins_manage_users(client, db):
    client.force_login(User.objects.create_user("visitor"))
    assert client.get("/users/").status_code == 403
    client.force_login(User.objects.create_user("admin", is_staff=True))
    assert client.get("/users/").status_code == 200
