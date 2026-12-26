import json
from pathlib import Path

import numpy as np
import pytest

from prediction.model_store import load_model
from prediction.optimization import minimize
from prediction.specs import SPECS
from prediction.training import train

ORIGINAL = json.loads(Path(__file__).with_name("original_predictions.json").read_text())


@pytest.mark.parametrize("name", SPECS)
def test_same_predictions_as_the_original_models(name):
    inputs = np.array(ORIGINAL[name]["inputs"], dtype=float)
    assert load_model(name).predict(inputs) == pytest.approx(ORIGINAL[name]["predictions"], abs=1e-3)


@pytest.mark.parametrize("name", SPECS)
def test_model_matches_its_description(name):
    assert tuple(load_model(name).features) == SPECS[name].features


@pytest.mark.parametrize("name", SPECS)
def test_optimizer_stays_within_the_bounds(name, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    model = load_model(name)
    bounds = {f: (m - s, m + s) for f, m, s in zip(model.features, model.mean, model.scale, strict=True)}
    lowest, inputs = minimize(model, bounds)
    assert all(bounds[f][0] - 1e-9 <= inputs[f] <= bounds[f][1] + 1e-9 for f in inputs)
    assert lowest == pytest.approx(max(model.predict([list(inputs.values())])[0], 0), abs=1e-3)
    assert not list(tmp_path.iterdir()), "no log files in the working directory"


def test_optimizer_accepts_fixed_values():
    model = load_model("ph")
    _, inputs = minimize(model, {"initial_pH": (8, 8)} | {f: (1, 20) for f in model.features[1:]})
    assert inputs["initial_pH"] == pytest.approx(8, abs=1e-5)


@pytest.mark.parametrize("name", SPECS)
def test_training(name, research_data, tmp_path, monkeypatch):
    model, assessment = train(name)
    assert assessment.rows == (24 if name == "bsf" else 16)
    monkeypatch.setattr("prediction.model_store.MODEL_DIR", tmp_path)
    model.save(name)
    load_model.cache_clear()
    try:
        inputs = np.array(ORIGINAL[name]["inputs"], dtype=float)
        assert load_model(name).predict(inputs) == pytest.approx(model.predict(inputs))
    finally:
        load_model.cache_clear()
