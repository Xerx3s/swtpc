import datetime

import pandas as pd
import pytest
import requests

from sodis_forecast import radiation
from sodis_forecast.disinfection import disinfect_until

ZONE = "Europe/Berlin"
START = pd.Timestamp("2026-07-01 09:00", tz=ZONE)
DARMSTADT = {"latitude": 49.87, "longitude": 8.66}
REQUEST = DARMSTADT | {"starting_hour": 9, "water_temperature": 18, "target_logdis": 4}


def weather(hours, radiation=800.0, air=25.0):
    index = pd.date_range(START, periods=int(hours * 4), freq="15min")
    return pd.DataFrame({"ghi_cloudy": radiation, "temp_air": air}, index=index)


def test_target_reached():
    course, message, duration = disinfect_until(weather(24), START, 18, 4)
    assert course["Log Dis"].iloc[-1] >= 4
    assert duration == len(course.index[1:]) * 0.25
    assert f"achieved after {duration:.2f} hours" in message


def test_sunset_before_the_target():
    data = weather(6, radiation=100)
    data.loc[START + pd.Timedelta(hours=1) :, "ghi_cloudy"] = 0
    course, message, duration = disinfect_until(data, START, 18, 4)
    assert duration == 1
    assert course["Log Dis"].iloc[-1] < 4
    assert "NOT reached" in message
    assert "achieved" not in message


def test_forecast_ends_before_the_target():
    _, message, _ = disinfect_until(weather(1, radiation=50), START, 18, 4)
    assert "NOT reached" in message


def test_cold_weather_is_mentioned_once():
    _, message, _ = disinfect_until(weather(24, air=10), START, 18, 4)
    assert message.count("may not be reliable") == 1


@pytest.fixture
def weather_service(monkeypatch, settings):
    settings.OWM_API_KEY = "test"

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            now = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
            return {
                "hourly": [
                    {"dt": int((now + datetime.timedelta(hours=h)).timestamp()), "temp": 25, "clouds": 10}
                    for h in range(48)
                ]
            }

    monkeypatch.setattr(radiation.requests, "get", lambda *args, **kwargs: Response())


@pytest.mark.parametrize("hour", [0, 9, 12, 23])
def test_forecast_api(client, weather_service, hour):
    response = client.post("/sodis/", REQUEST | {"starting_hour": hour}, content_type="application/json")
    assert response.status_code == 200, response.json()
    result = response.json()["result"]
    assert len({len(column) for column in result.values()}) == 1
    assert result["time"][0][11:16] == f"{hour:02}:00"


def test_weather_service_down(client, monkeypatch, settings):
    settings.OWM_API_KEY = "secret-key"

    def fail(*args, **kwargs):
        raise requests.ConnectionError("https://…?appid=secret-key")

    monkeypatch.setattr(radiation.requests, "get", fail)
    response = client.post("/sodis/", REQUEST, content_type="application/json")
    assert response.status_code == 503
    assert "secret-key" not in response.content.decode()


def test_sun_hours(client):
    hours = client.get("/sun_hours/", DARMSTADT).json()
    assert 5 <= hours["rise"] <= 10
    assert 16 <= hours["set"] <= 22
    assert client.get("/sun_hours/", {"latitude": 89, "longitude": 0}).json() == {"rise": 0, "set": 23}
    assert client.get("/sun_hours/", {"latitude": 123, "longitude": 0}).status_code == 400
