import numpy as np
import pytest
from django.db import connection

from db_connection.models import bsf_data, flocculation_data


@pytest.fixture(autouse=True)
def no_rate_limit(settings):
    settings.RATE_LIMIT = False


@pytest.fixture
def research_data(db):
    """Invented data with the same structure as the research database."""
    random = np.random.default_rng(1)
    flocculation_data.objects.bulk_create(
        flocculation_data(
            surface_water=["model suspension", "Rhein"][i % 2],
            flocculant=["Moringa", "Kaktus"][i % 2],
            initial_pH=random.uniform(7, 9),
            initial_EC=random.integers(300, 900),
            initial_turbidity=random.integers(20, 300),
            floc_dose=random.integers(50, 400),
            floc_concentration=20,
            floc_saline_Molarity=0.3,
            floc_cactus_share=random.integers(0, 100),
            floc_vol=random.uniform(2, 20),
            saline_concentration=random.uniform(1, 6),
            final_pH=random.uniform(7, 9),
            final_EC=random.integers(400, 1500),
            final_turbidity=random.integers(1, 60),
            cal_final_EC=1,
            delta_EC=1,
            stirring_speed_coagulation_phase=100,
            duration_coagulation_phase=random.integers(1, 5),
            stirring_speed_flocculation_phase=20,
            duration_flocculation_phase=15,
            duration_sedimentation_phase=random.integers(20, 60),
        )
        for i in range(80)
    )
    bsf_data.objects.bulk_create(
        bsf_data(
            diameter=random.integers(20, 50),
            material="sand",
            material_height=random.uniform(5, 60),
            mean_grain_diameter=random.uniform(0.1, 0.4),
            mean_flow=random.uniform(5, 50),
            mean_pause=random.integers(1, 24),
            time_schmutzdecke=random.integers(5, 40),
            initial_turbidity=random.integers(5, 100),
            final_turbidity=random.integers(0, 10),
            min_grain_diameter=0,
            max_grain_diameter=1,
            min_flow=0,
            max_flow=1,
            min_pause=0,
            max_pause=1,
            initial_ecoli=1,
            final_ecoli=0,
        )
        for _ in range(60)
    )


@pytest.fixture
def alumina_data(db):
    """The alumina tables were created by hand, so the test has to bring its own."""
    with connection.cursor() as cursor:
        cursor.execute("DROP TABLE IF EXISTS db_connection_aaa_data, db_connection_aaa_comp_data")
        cursor.execute(
            "CREATE TABLE db_connection_aaa_data (time float, concentration float, coverage float)"
        )
        cursor.execute(
            "CREATE TABLE db_connection_aaa_comp_data "
            '(concentration float, "Cl" float, "SO4" float, "HCO3" float, "HPO4" float, "As" float)'
        )
        cursor.executemany(
            "INSERT INTO db_connection_aaa_data VALUES (%s, %s, %s)",
            [(t, c, 0.01 * t * c) for t in range(0, 121, 20) for c in range(0, 21, 4)],
        )
        # Like the real table: arsenic was measured at other concentrations than the rest.
        cursor.executemany(
            "INSERT INTO db_connection_aaa_comp_data VALUES (%s, %s, %s, %s, %s, %s)",
            [
                (0, 0, 0, 0, 0, 0),
                (0.1, None, None, None, None, -0.08),
                (0.5, None, None, None, None, -0.18),
                (10, -0.01, -0.02, -0.03, -0.04, None),
                (100, -0.1, -0.2, -0.3, -0.4, None),
            ],
        )
