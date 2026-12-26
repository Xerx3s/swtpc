"""Water temperature and disinfection of a bottle in the sun."""

from math import exp

import pandas as pd

# Kinetics (Hom's law), see disinfection_step()
TIME_EXPONENT = 1.3405
K1 = 1800  # based on SODIS potential (k_Syn)
K2 = 1.1437e28
EA1 = 7417.744722  # Ea/R in K
EA2 = 22780.93448  # Ea/R in K
ALPHA = 1.60547561
RATE_CORRECTION = 1.75  # divides the log reduction to get the correct disinfection rate

# Bottle and water
SURFACE = 0.065  # m²
SHARE_FACING_SUN = 0.5
HEAT_SHARE_OF_RADIATION = 0.4
MASS = 1  # kg of water
HEAT_CAPACITY = 4181  # J/(kg K)
TRANSMITTANCE = 0.9  # of the bottle
EMISSIVITY = 0.91  # of water
STEFAN_BOLTZMANN = 5.67e-8  # W/(m² K⁴)

KELVIN = 273.0
TIME_STEP = pd.Timedelta(minutes=15)
RELIABLE_AIR_TEMPERATURE = 20  # °C


def disinfection_step(temperature: float, radiation: float, elapsed: float, step: float) -> float:
    """Additional log reduction within one time step (times in minutes).

    Moreno-SanSegundo et al.: SODIS potential: A novel parameter to assess the
    suitability of solar water disinfection worldwide.
    Chemical Engineering Journal 419 (2021), 129889.
    https://www.sciencedirect.com/science/article/pii/S138589472101473X
    """
    kelvin = KELVIN + temperature
    rate = K1 * radiation**ALPHA * exp(-EA1 / kelvin) + K2 * exp(-EA2 / kelvin)
    return rate * ((elapsed + step) ** TIME_EXPONENT - elapsed**TIME_EXPONENT)


def temperature_change(water: float, air: float, radiation: float) -> float:
    """Change of the water temperature within one time step.

    The bottle itself is not considered for the heat loss.
    """
    base = SURFACE * TIME_STEP.total_seconds() / (MASS * HEAT_CAPACITY)
    gain = base * HEAT_SHARE_OF_RADIATION * SHARE_FACING_SUN * TRANSMITTANCE * radiation
    loss = base * EMISSIVITY * STEFAN_BOLTZMANN * ((KELVIN + water) ** 4 - (KELVIN + air) ** 4)
    return gain - loss


def disinfect_until(
    weather: pd.DataFrame, start: pd.Timestamp, water_temperature: float, target: float
) -> tuple[pd.DataFrame, str, float]:
    """Step through the forecast until the target log reduction is reached.

    ``weather`` needs the columns "ghi_cloudy" (W/m²) and "temp_air" (°C) every 15 minutes.
    Returns the course over time, a message for the user and the duration in hours.
    """
    now = start
    log_reduction = 0.0
    rows = {start: (water_temperature, log_reduction)}
    messages = []
    reason_to_stop = None

    while log_reduction < target:
        if now not in weather.index:
            reason_to_stop = "The weather forecast ends before the target is reached."
            break
        radiation, air = weather.loc[now, ["ghi_cloudy", "temp_air"]]
        if radiation == 0:
            reason_to_stop = "Not enough sun time left."
            break
        if air < RELIABLE_AIR_TEMPERATURE and not messages:
            messages.append("Due to ambient temperatures below 20 °C, the prediction may not be reliable.")

        elapsed = (now - start).total_seconds() / 60
        water_temperature += temperature_change(water_temperature, air, radiation)
        log_reduction += (
            disinfection_step(air, radiation, elapsed, TIME_STEP.total_seconds() / 60) / RATE_CORRECTION
        )
        now += TIME_STEP
        rows[now] = (water_temperature, log_reduction)

    duration = (now - start).total_seconds() / 3600
    if reason_to_stop:
        messages.append(
            f"{reason_to_stop} The target log disinfection of {target} is NOT reached: "
            f"only {log_reduction:.1f} after {duration:.2f} hours."
        )
    else:
        messages.append(f"A log disinfection of {log_reduction:.1f} is achieved after {duration:.2f} hours.")

    course = pd.DataFrame.from_dict(rows, orient="index", columns=["Water Temp", "Log Dis"])
    return course, "\n".join(messages), duration
