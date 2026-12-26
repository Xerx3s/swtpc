"""Activated alumina: how much fluoride one gram adsorbs (coverage in mg/g)."""

import numpy as np
from django.db import connection
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator

GRID_POINTS = 50
COMPETING_IONS = ("Cl", "SO4", "HCO3", "HPO4", "As")


class OutsideResearchData(ValueError):
    """No statement is possible for this combination of concentration and time."""


def read_columns(table: str, columns: tuple[str, ...]) -> np.ndarray:
    """Read columns as an array. The table and column names are constants of this module."""
    quote = connection.ops.quote_name
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT {', '.join(map(quote, columns))} FROM {quote(table)}")
        return np.array(cursor.fetchall(), dtype=float)


def reduction_factor(competing: dict[str, float]) -> float:
    """Effect of other ions that occupy the same places on the alumina.

    Above the highest concentration in the research data, its reduction is used.
    """
    data = read_columns("db_connection_aaa_comp_data", ("concentration", *COMPETING_IONS))
    data = data[data[:, 0].argsort()]
    concentrations = data[:, 0]
    factor = 1.0
    for column, ion in enumerate(COMPETING_IONS, start=1):
        # Each ion was only measured at some of the concentrations.
        measured = ~np.isnan(data[:, column])
        factor *= 1 + np.interp(competing[ion], concentrations[measured], data[measured, column])
    return factor


def coverage(contact_time: float, concentration: float, competing: dict[str, float]) -> float:
    data = read_columns("db_connection_aaa_data", ("time", "concentration", "coverage"))
    points, known_coverage = data[:, :2], data[:, 2]
    times = np.linspace(points[:, 0].min(), points[:, 0].max(), GRID_POINTS)
    concentrations = np.linspace(points[:, 1].min(), points[:, 1].max(), GRID_POINTS)
    time_grid, concentration_grid = np.meshgrid(times, concentrations)
    grid = LinearNDInterpolator(points, known_coverage)(time_grid, concentration_grid)

    interpolate = RegularGridInterpolator((concentrations, times), grid, method="nearest")
    try:
        value = interpolate([[concentration, contact_time]])[0]
    except ValueError as error:
        raise OutsideResearchData from error
    if np.isnan(value):
        raise OutsideResearchData
    return float(value * reduction_factor(competing))
