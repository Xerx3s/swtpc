from sodis_forecast.disinfection import disinfect_until
from sodis_forecast.radiation import location_for, next_start, radiation_forecast


def forecast(
    latitude: float, longitude: float, starting_hour: int, water_temperature: int, target_logdis: int
) -> tuple[dict[str, list], str, float]:
    """Course of the solar disinfection, a message for the user and the duration in hours."""
    location = location_for(latitude, longitude)
    start = next_start(starting_hour, str(location.tz))
    weather = radiation_forecast(location, start)
    course, message, duration = disinfect_until(weather, start, water_temperature, target_logdis)
    table = weather.join(course).dropna()
    result = {
        "time": [time.isoformat() for time in table.index],
        "actual Radiation": table["ghi_cloudy"].tolist(),
        "total Clouds": table["total_clouds"].tolist(),
        "Air Temp": table["temp_air"].tolist(),
        "Water Temp": table["Water Temp"].tolist(),
        "Log Dis": table["Log Dis"].tolist(),
    }
    return result, message, duration
