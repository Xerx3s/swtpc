"""Load, use and save the trained prediction models.

A model is stored as plain JSON (preprocessing values plus the XGBoost trees)
instead of a pickle. Pickles only load with the library versions they were
written with and can execute code when they are opened.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import xgboost as xgb

MODEL_DIR = Path(__file__).resolve().parent / "models"


@dataclass
class PredictionModel:
    features: list[str]
    impute: np.ndarray  # replacement for missing values
    mean: np.ndarray
    scale: np.ndarray
    support: np.ndarray  # which features the trees use
    booster: xgb.Booster

    def predict(self, values) -> np.ndarray:
        """Predict one value per row. ``values`` has the shape (rows, features)."""
        x = np.asarray(values, dtype=float)
        x = np.where(np.isnan(x), self.impute, x)
        x = (x - self.mean) / self.scale
        return self.booster.inplace_predict(x[:, self.support])

    def predict_one(self, values) -> float:
        return round(float(self.predict([values])[0]), 1)

    def save(self, name: str) -> Path:
        path = MODEL_DIR / f"{name}.json"
        content = {
            "features": list(self.features),
            "impute": self.impute.tolist(),
            "mean": self.mean.tolist(),
            "scale": self.scale.tolist(),
            "support": self.support.tolist(),
            "booster": json.loads(self.booster.save_raw("json").decode()),
        }
        # Write first, then swap: a running server never sees half a file.
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(content, separators=(",", ":")))
        temporary.replace(path)
        return path


@lru_cache
def load_model(name: str) -> PredictionModel:
    content = json.loads((MODEL_DIR / f"{name}.json").read_text())
    # One thread is enough for these small models. More slow each other down under load.
    booster = xgb.Booster({"nthread": 1})
    booster.load_model(bytearray(json.dumps(content["booster"]).encode()))
    return PredictionModel(
        features=content["features"],
        impute=np.array(content["impute"]),
        mean=np.array(content["mean"]),
        scale=np.array(content["scale"]),
        support=np.array(content["support"]),
        booster=booster,
    )
