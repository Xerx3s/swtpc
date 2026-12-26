"""Solar radiation under the forecast cloud cover."""

import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from django.conf import settings
from pvlib.location import Location
from tzfpy import get_tz

WEATHER_URL = "https://api.openweathermap.org/data/3.0/onecall"
CLOUDY_SHARE = 0.35  # share of the clear sky radiation that is left at 100 % clouds


class WeatherUnavailable(Exception):
    pass


def location_for(latitude: float, longitude: float) -> Location:
    zone = get_tz(longitude, latitude)
    return Location(latitude, longitude, tz=zone, altitude=0)


def next_start(hour: int, zone: str) -> pd.Timestamp:
    """Today at the given hour, or tomorrow if this hour has already begun."""
    now = datetime.datetime.now(tz=ZoneInfo(zone))
    start = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if hour <= now.hour:
        start += datetime.timedelta(days=1)
    return pd.Timestamp(start)


def fetch_weather(location: Location) -> pd.DataFrame:
    """Air temperature (°C) and cloud cover (%) for the next 48 hours."""
    if not settings.OWM_API_KEY:
        raise WeatherUnavailable("OWM_API_KEY is not set.")
    try:
        response = requests.get(
            WEATHER_URL,
            params={
                "lat": location.latitude,
                "lon": location.longitude,
                "appid": settings.OWM_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        response.raise_for_status()
        hourly = response.json()["hourly"]
    except (requests.RequestException, KeyError) as error:
        # Without the original error: its text contains the address with the API key.
        raise WeatherUnavailable(f"Weather service failed: {type(error).__name__}") from None
    times = pd.to_datetime([hour["dt"] for hour in hourly], unit="s", utc=True).tz_convert(location.tz)
    return pd.DataFrame(
        {"temp_air": [hour["temp"] for hour in hourly], "total_clouds": [hour["clouds"] for hour in hourly]},
        index=times,
        dtype=float,
    )


def radiation_forecast(location: Location, start: pd.Timestamp) -> pd.DataFrame:
    """Clear sky and cloudy radiation (W/m²) with the weather, every 15 minutes.

    The cloud cover reduces the radiation linearly, see Larson et al.: Day-ahead
    forecasting of solar power output from photovoltaic plants in the American
    Southwest. Renewable Energy 91 (2016), 11-20.
    """
    times = pd.date_range(start, start + pd.Timedelta(days=2), freq="1h")
    # Two different time zone objects for the same zone would turn the joined times into UTC.
    weather = fetch_weather(location).tz_convert(start.tz)
    data = location.get_clearsky(times)[["ghi"]].join(weather).dropna()
    clear_share = 1 - data["total_clouds"] / 100
    data["ghi_cloudy"] = (CLOUDY_SHARE + (1 - CLOUDY_SHARE) * clear_share) * data["ghi"]
    return data.resample("15min").interpolate()


def sun_hours(latitude: float, longitude: float) -> tuple[int, int]:
    """Hour after sunrise (before, the radiation is still 0) and hour of sunset."""
    location = location_for(latitude, longitude)
    noon = pd.Timestamp.now(tz=location.tz).normalize() + pd.Timedelta(hours=12)
    sun = location.get_sun_rise_set_transit(pd.DatetimeIndex([noon]), method="spa").iloc[0]
    if pd.isna(sun["sunrise"]) or pd.isna(sun["sunset"]):  # polar day or night
        return 0, 23
    return min(sun["sunrise"].hour + 1, 23), sun["sunset"].hour
