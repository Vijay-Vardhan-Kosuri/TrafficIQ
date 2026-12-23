"""Machine Learning traffic condition prediction module using Scikit-Learn."""
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline

FEATURE_COLUMNS = [
    "hour",
    "day_of_week",
    "is_weekend",
    "current_density",
    "rolling_mean_density",
    "rolling_std_density",
    "vehicle_count",
    "horizon_minutes",
]


@dataclass
class PredictionOutput:
    predicted_density: float
    congestion_probability: float
    expected_condition: str
    confidence_lower: float
    confidence_upper: float
    features: dict


@dataclass
class EvaluationMetrics:
    mae: float
    rmse: float
    r2: float
    sample_count: int


class TrafficPredictor:
    """
    Time-series / regression predictor for short-term traffic density & congestion probability.
    """

    def __init__(self, model_path: str | None = None):
        self.model_path = model_path
        self.pipeline: Pipeline | None = None
        self.metrics: EvaluationMetrics | None = None
        if model_path and Path(model_path).exists():
            self.load(model_path)

    @staticmethod
    def build_feature_row(
        timestamp: datetime,
        current_density: float,
        rolling_mean_density: float | None = None,
        rolling_std_density: float | None = None,
        vehicle_count: int = 10,
        horizon_minutes: int = 30,
    ) -> dict:
        hour = timestamp.hour
        dow = timestamp.weekday()
        return {
            "hour": hour,
            "day_of_week": dow,
            "is_weekend": 1 if dow >= 5 else 0,
            "current_density": float(current_density),
            "rolling_mean_density": float(
                rolling_mean_density if rolling_mean_density is not None else current_density
            ),
            "rolling_std_density": float(
                rolling_std_density if rolling_std_density is not None else 4.0
            ),
            "vehicle_count": int(vehicle_count),
            "horizon_minutes": int(horizon_minutes),
        }

    def generate_baseline_training_data(self, n_samples: int = 360, seed: int = 42) -> pd.DataFrame:
        """
        Generate structured historical-style training samples when insufficient DB history exists.
        Models morning/evening rush peaks, weekend attenuation, and horizon decay.
        """
        rng = np.random.default_rng(seed)
        rows = []
        for _ in range(n_samples):
            hour = int(rng.integers(0, 24))
            dow = int(rng.integers(0, 7))
            is_weekend = 1 if dow >= 5 else 0
            rush_factor = (
                26.0 * math.exp(-((hour - 9) ** 2) / 6.0)
                + 30.0 * math.exp(-((hour - 18) ** 2) / 7.0)
            )
            if is_weekend:
                rush_factor *= 0.55
            current_density = float(np.clip(18.0 + rush_factor + rng.normal(0, 7.0), 2.0, 96.0))
            rolling_mean = float(np.clip(current_density + rng.normal(0, 3.5), 2.0, 96.0))
            rolling_std = float(np.clip(abs(rng.normal(5.0, 2.5)), 0.5, 18.0))
            vehicle_count = int(max(1, round((current_density / 100.0) * 35 + rng.normal(0, 2))))
            horizon = int(rng.choice([15, 30, 60]))

            # Target density evolves toward rush_factor + momentum
            momentum = (current_density - rolling_mean) * (0.45 if horizon == 15 else 0.25)
            target = float(
                np.clip(
                    0.65 * current_density + 0.35 * (20.0 + rush_factor) + momentum + rng.normal(0, 3.2),
                    1.0,
                    99.0,
                )
            )
            rows.append(
                {
                    "hour": hour,
                    "day_of_week": dow,
                    "is_weekend": is_weekend,
                    "current_density": current_density,
                    "rolling_mean_density": rolling_mean,
                    "rolling_std_density": rolling_std,
                    "vehicle_count": vehicle_count,
                    "horizon_minutes": horizon,
                    "target_density": target,
                }
            )
        return pd.DataFrame(rows)

    def train(self, df: pd.DataFrame | None = None, test_fraction: float = 0.2) -> EvaluationMetrics:
        """Train RandomForestRegressor pipeline and evaluate on a held-out test split."""
        if df is None or len(df) < 30:
            df = self.generate_baseline_training_data()

        X = df[FEATURE_COLUMNS].copy()
        y = df["target_density"].astype(float).values

        split_idx = max(1, int(len(df) * (1.0 - test_fraction)))
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        self.pipeline = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                (
                    "regressor",
                    RandomForestRegressor(
                        n_estimators=80,
                        max_depth=10,
                        random_state=42,
                        n_jobs=1,
                    ),
                ),
            ]
        )
        self.pipeline.fit(X_train, y_train)

        preds = self.pipeline.predict(X_test)
        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(math.sqrt(mean_squared_error(y_test, preds)))
        r2 = float(r2_score(y_test, preds)) if len(y_test) > 1 else 0.0

        self.metrics = EvaluationMetrics(
            mae=round(mae, 3),
            rmse=round(rmse, 3),
            r2=round(r2, 4),
            sample_count=len(y_test),
        )
        return self.metrics

    def predict(
        self,
        timestamp: datetime,
        current_density: float,
        rolling_mean_density: float | None = None,
        rolling_std_density: float | None = None,
        vehicle_count: int = 10,
        horizon_minutes: int = 30,
    ) -> PredictionOutput:
        """Predict traffic density, congestion probability, and uncertainty bounds."""
        if self.pipeline is None:
            self.train()

        feat = self.build_feature_row(
            timestamp=timestamp,
            current_density=current_density,
            rolling_mean_density=rolling_mean_density,
            rolling_std_density=rolling_std_density,
            vehicle_count=vehicle_count,
            horizon_minutes=horizon_minutes,
        )
        X_df = pd.DataFrame([feat], columns=FEATURE_COLUMNS)
        imputed = self.pipeline.named_steps["imputer"].transform(X_df)
        forest = self.pipeline.named_steps["regressor"]
        tree_preds = np.array([tree.predict(imputed)[0] for tree in forest.estimators_])

        mean_pred = float(np.clip(np.mean(tree_preds), 0.0, 100.0))
        std_pred = float(np.std(tree_preds))
        lower = float(np.clip(mean_pred - 1.645 * std_pred, 0.0, 100.0))
        upper = float(np.clip(mean_pred + 1.645 * std_pred, 0.0, 100.0))

        # Logistic mapping from predicted density to congestion probability
        congestion_prob = 1.0 / (1.0 + math.exp(-(mean_pred - 50.0) / 10.0))

        if mean_pred >= 75:
            condition = "severe"
        elif mean_pred >= 55:
            condition = "heavy"
        elif mean_pred >= 35:
            condition = "moderate"
        else:
            condition = "low"

        return PredictionOutput(
            predicted_density=round(mean_pred, 2),
            congestion_probability=round(congestion_prob, 4),
            expected_condition=condition,
            confidence_lower=round(lower, 2),
            confidence_upper=round(upper, 2),
            features=feat,
        )

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"pipeline": self.pipeline, "metrics": self.metrics}, path)

    def load(self, path: str):
        data = joblib.load(path)
        self.pipeline = data["pipeline"]
        self.metrics = data.get("metrics")
