"""Search for the inputs with the lowest predicted value (particle swarm)."""

import os
from pathlib import Path

import numpy as np

# pyswarms reads this when it is imported.
os.environ.setdefault("LOG_CFG", str(Path(__file__).with_name("pyswarms_logging.yaml")))

from pyswarms.single.global_best import GlobalBestPSO  # noqa: E402

from prediction.model_store import PredictionModel  # noqa: E402

PARTICLES = 50
ITERATIONS = 100
OPTIONS = {"c1": 0.5, "c2": 0.3, "w": 0.9}
SMALLEST_RANGE = 1e-6


def minimize(
    model: PredictionModel, bounds: dict[str, tuple[float, float]]
) -> tuple[float, dict[str, float]]:
    """Return the lowest prediction (at least 0) and the inputs that lead to it."""
    lower = np.array([bounds[name][0] for name in model.features], dtype=float)
    upper = np.array([bounds[name][1] for name in model.features], dtype=float)
    # The swarm needs a real range, also where the user fixed a value.
    upper = np.maximum(upper, lower + SMALLEST_RANGE)

    swarm = GlobalBestPSO(
        n_particles=PARTICLES, dimensions=len(model.features), options=OPTIONS, bounds=(lower, upper)
    )
    lowest, position = swarm.optimize(model.predict, iters=ITERATIONS, verbose=False)
    inputs = {name: float(value) for name, value in zip(model.features, position, strict=True)}
    return max(float(lowest), 0.0), inputs
