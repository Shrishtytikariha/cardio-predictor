"""FastAPI backend for heart disease prediction and lifestyle recommendations."""

from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import get_connection, init_db
from backend.predict import predict
from backend.recommendations import get_recommendations, save_prediction
from backend.seed_data import seed_recommendations

app = FastAPI(
    title="Heart Disease Prediction API",
    description="Predict heart disease risk and get personalized avoid/adapt lifestyle guidance.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PatientInput(BaseModel):
    age: int = Field(..., ge=1, le=120)
    sex: int = Field(..., ge=0, le=1, description="0=male, 1=female")
    cp: int = Field(..., ge=0, le=3, description="Chest pain type")
    trestbps: int = Field(..., ge=80, le=250, description="Resting blood pressure")
    chol: int = Field(..., ge=100, le=600, description="Serum cholesterol")
    fbs: int = Field(..., ge=0, le=1, description="Fasting blood sugar > 120")
    restecg: int = Field(..., ge=0, le=2, description="Resting ECG result")
    thalach: int = Field(..., ge=60, le=220, description="Max heart rate")
    exang: int = Field(..., ge=0, le=1, description="Exercise angina")
    oldpeak: float = Field(..., ge=0, le=10, description="ST depression")
    slope: int = Field(..., ge=0, le=2, description="ST slope")
    ca: int = Field(..., ge=0, le=4, description="Major vessels")
    thal: int = Field(..., ge=0, le=3, description="Thalium test result")
    save_history: bool = Field(default=True)


@app.on_event("startup")
def startup() -> None:
    init_db()
    seed_recommendations()


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Heart Disease Prediction API", "docs": "/docs"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict")
def predict_endpoint(patient: PatientInput) -> dict[str, Any]:
    features = patient.model_dump(exclude={"save_history"})
    result = predict(features)
    recommendations = get_recommendations(features, result["prediction"])

    history_id: Optional[int] = None
    if patient.save_history:
        history_id = save_prediction(features, result)

    return {
        "prediction": result,
        "recommendations": recommendations,
        "history_id": history_id,
        "disclaimer": "This tool is for educational purposes only and is not a substitute for professional medical advice.",
    }


@app.get("/recommendations")
def recommendations_only(
    prediction: int,
    chol: int = 200,
    trestbps: int = 120,
    fbs: int = 0,
    exang: int = 0,
    restecg: int = 0,
    age: int = 50,
) -> dict[str, Any]:
    if prediction not in (0, 1):
        raise HTTPException(status_code=400, detail="prediction must be 0 or 1")

    features = {
        "chol": chol,
        "trestbps": trestbps,
        "fbs": fbs,
        "exang": exang,
        "restecg": restecg,
        "age": age,
    }
    return get_recommendations(features, prediction)


@app.get("/history")
def prediction_history(limit: int = 20) -> list[dict[str, Any]]:
    init_db()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, created_at, features_json, prediction, probability, risk_level
        FROM prediction_history
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/recommendations/all")
def all_recommendations() -> dict[str, list[dict[str, Any]]]:
    init_db()
    seed_recommendations()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM recommendations ORDER BY condition_type, category, priority"
    ).fetchall()
    conn.close()

    grouped: dict[str, list] = {"avoid": [], "adapt": []}
    for row in rows:
        grouped[row["category"]].append(dict(row))
    return grouped
