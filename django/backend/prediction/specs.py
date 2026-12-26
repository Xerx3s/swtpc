"""Which data and which columns each prediction model is trained on.

The order of ``features`` is the order in which the model expects its inputs.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    table: str  # model name in the app "db_connection"
    features: tuple[str, ...]
    target: str
    # How often every row is used. Values above 1 put copies of the same row
    # into both the training and the test set, so the test score is too good.
    copies: int = 1


SPECS = {
    "ec": ModelSpec(
        table="flocculation_data",
        features=(
            "initial_EC",
            "floc_concentration",
            "floc_saline_Molarity",
            "floc_dose",
            "floc_vol",
            "saline_concentration",
        ),
        target="final_EC",
    ),
    "ph": ModelSpec(
        table="flocculation_data",
        features=("initial_pH", "floc_concentration", "floc_saline_Molarity", "floc_dose"),
        target="final_pH",
    ),
    "tur": ModelSpec(
        table="flocculation_data",
        features=(
            "initial_pH",
            "initial_EC",
            "initial_turbidity",
            "floc_saline_Molarity",
            "floc_dose",
            "floc_cactus_share",
            "stirring_speed_coagulation_phase",
            "duration_coagulation_phase",
            "stirring_speed_flocculation_phase",
            "duration_flocculation_phase",
            "duration_sedimentation_phase",
        ),
        target="final_turbidity",
    ),
    "bsf": ModelSpec(
        table="bsf_data",
        features=(
            "diameter",
            "material_height",
            "mean_grain_diameter",
            "mean_flow",
            "mean_pause",
            "time_schmutzdecke",
            "initial_turbidity",
        ),
        target="final_turbidity",
        copies=2,
    ),
}
