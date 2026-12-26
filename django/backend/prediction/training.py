"""Train the prediction models from the research data in the database."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
import xgboost as xgb
from django.apps import apps
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from prediction.model_store import PredictionModel
from prediction.specs import SPECS

RANDOM_STATE = 42
TEST_SHARE = 0.2
MIN_VARIANCE = 0.8 * (1 - 0.8)


@dataclass
class Assessment:
    rows: int
    train_score: float
    test_score: float
    rmse: float
    mae: float


def load_dataset(name: str) -> tuple[pd.DataFrame, pd.Series]:
    spec = SPECS[name]
    table = apps.get_model("db_connection", spec.table)
    columns = [*spec.features, spec.target]
    data = pd.DataFrame(table.objects.order_by("id").values_list(*columns), columns=columns)
    if data.empty:
        raise ValueError(f"No research data for the model '{name}' in the database.")
    data = pd.concat([data.astype(float)] * spec.copies)
    return data[list(spec.features)], data[spec.target]


def train(name: str) -> tuple[PredictionModel, Assessment]:
    features, target = load_dataset(name)
    x_train, x_test, y_train, y_test = train_test_split(
        features.to_numpy(), target.to_numpy(), test_size=TEST_SHARE, random_state=RANDOM_STATE
    )

    imputer = SimpleImputer(missing_values=np.nan, strategy="mean")
    scaler = StandardScaler()
    selector = VarianceThreshold(threshold=MIN_VARIANCE)
    prepared = selector.fit_transform(scaler.fit_transform(imputer.fit_transform(x_train)))
    regressor = xgb.XGBRegressor().fit(prepared, y_train)

    model = PredictionModel(
        features=list(features.columns),
        impute=imputer.statistics_,
        mean=scaler.mean_,
        scale=scaler.scale_,
        support=selector.get_support(),
        booster=regressor.get_booster(),
    )
    predicted = model.predict(x_test)
    return model, Assessment(
        rows=len(y_test),
        train_score=r2_score(y_train, model.predict(x_train)),
        test_score=r2_score(y_test, predicted),
        rmse=root_mean_squared_error(y_test, predicted),
        mae=mean_absolute_error(y_test, predicted),
    )
