"""Train and persist the heart disease prediction pipeline."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import boxcox
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "heart.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "heart_disease_pipeline.pkl"

CATEGORICAL_COLS = ["cp", "restecg", "thal"]
CONTINUOUS_COLS = ["age", "trestbps", "chol", "thalach", "oldpeak"]
BINARY_COLS = ["sex", "fbs", "exang", "slope", "ca"]
FEATURE_COLS = [
    "age", "sex", "trestbps", "chol", "fbs", "thalach", "exang",
    "oldpeak", "slope", "ca",
    "cp_1", "cp_2", "cp_3",
    "restecg_1", "restecg_2",
    "thal_1", "thal_2", "thal_3",
]


def load_and_preprocess() -> tuple[pd.DataFrame, pd.Series, dict]:
    df = pd.read_csv(DATA_PATH)

    df = pd.get_dummies(df, columns=CATEGORICAL_COLS, drop_first=True)
    for col in BINARY_COLS + ["target"]:
        df[col] = df[col].astype(int)

    x = df.drop("target", axis=1)
    y = df["target"]

    x_train, _, y_train, _ = train_test_split(
        x, y, test_size=0.2, random_state=0, stratify=y
    )

    boxcox_lambdas: dict[str, float] = {}
    x_train = x_train.copy()
    for col in CONTINUOUS_COLS:
        values = x_train[col].copy()
        if col == "oldpeak":
            values = values + 0.001
        if values.min() > 0:
            transformed, lam = boxcox(values)
            x_train[col] = transformed
            boxcox_lambdas[col] = float(lam)

    metadata = {
        "categorical_cols": CATEGORICAL_COLS,
        "continuous_cols": CONTINUOUS_COLS,
        "binary_cols": BINARY_COLS,
        "feature_cols": FEATURE_COLS,
        "boxcox_lambdas": boxcox_lambdas,
    }

    return x_train[FEATURE_COLS], y_train, metadata


def train_and_save() -> Path:
    x_train, y_train, metadata = load_and_preprocess()

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("svm", SVC(kernel="linear", probability=True, random_state=0)),
    ])

    param_grid = {
        "svm__C": [0.001, 0.01, 0.1, 1, 10],
        "svm__gamma": ["scale", "auto"],
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    search = GridSearchCV(
        pipeline,
        param_grid,
        scoring="recall",
        cv=cv,
        n_jobs=-1,
    )
    search.fit(x_train, y_train)

    artifact = {
        "model": search.best_estimator_,
        "metadata": metadata,
        "best_params": search.best_params_,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, MODEL_PATH)
    return MODEL_PATH


if __name__ == "__main__":
    path = train_and_save()
    print(f"Model saved to {path}")
