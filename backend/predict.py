"""Heart disease prediction using the saved SVM pipeline."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import boxcox

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "heart_disease_pipeline.pkl"

_artifact = None


def _load_artifact() -> dict:
    global _artifact
    if _artifact is None:
        if not MODEL_PATH.exists():
            from backend.train_model import train_and_save
            train_and_save()
        _artifact = joblib.load(MODEL_PATH)
    return _artifact


def preprocess_input(features: dict) -> pd.DataFrame:
    artifact = _load_artifact()
    metadata = artifact["metadata"]

    row = {col: features[col] for col in metadata["binary_cols"]}
    for col in metadata["continuous_cols"]:
        row[col] = features[col]

    for cat_col in metadata["categorical_cols"]:
        value = int(features[cat_col])
        for dummy in metadata["feature_cols"]:
            if dummy.startswith(f"{cat_col}_"):
                suffix = int(dummy.split("_")[1])
                row[dummy] = 1 if value == suffix else 0

    df = pd.DataFrame([row])

    for col, lam in metadata["boxcox_lambdas"].items():
        values = df[col].astype(float).copy()
        if col == "oldpeak":
            values = values + 0.001
        df[col] = boxcox(values, lmbda=lam)

    return df[metadata["feature_cols"]]


def predict(features: dict) -> dict:
    artifact = _load_artifact()
    model = artifact["model"]
    x = preprocess_input(features)

    prediction = int(model.predict(x)[0])
    probability = float(model.predict_proba(x)[0][1])

    if prediction == 1:
        risk_level = "high" if probability >= 0.75 else "moderate"
    else:
        risk_level = "low" if probability <= 0.25 else "moderate"

    return {
        "prediction": prediction,
        "probability": round(probability, 4),
        "risk_level": risk_level,
        "label": "Heart Disease Detected" if prediction == 1 else "No Heart Disease Detected",
    }
