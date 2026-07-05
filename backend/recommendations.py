"""Recommendation engine: SQLite rules + external API fallback."""

import json
from typing import Any

import requests

from backend.database import get_connection, init_db
from backend.seed_data import seed_recommendations

API_FALLBACK_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/Cardiovascular_disease"


def _detect_conditions(features: dict, prediction: int) -> list[str]:
    conditions: list[str] = []

    if prediction == 1:
        conditions.append("heart_disease")
    else:
        conditions.append("healthy")

    if features.get("chol", 0) >= 240:
        conditions.append("high_cholesterol")
    if features.get("trestbps", 0) >= 140:
        conditions.append("hypertension")
    if features.get("fbs", 0) == 1:
        conditions.append("high_blood_sugar")
    if features.get("exang", 0) == 1:
        conditions.append("exercise_angina")
    if features.get("restecg", 0) in (1, 2):
        conditions.append("abnormal_ecg")
    if features.get("age", 0) >= 55:
        conditions.append("senior_risk")

    return list(dict.fromkeys(conditions))


def _fetch_from_db(conditions: list[str]) -> dict[str, list[dict[str, Any]]]:
    init_db()
    seed_recommendations()

    conn = get_connection()
    cursor = conn.cursor()
    placeholders = ",".join("?" * len(conditions))

    rows = cursor.execute(
        f"""
        SELECT category, condition_type, title, description, priority, source
        FROM recommendations
        WHERE condition_type IN ({placeholders})
        ORDER BY priority ASC, id ASC
        """,
        conditions,
    ).fetchall()
    conn.close()

    result: dict[str, list[dict[str, Any]]] = {"avoid": [], "adapt": []}
    seen_titles: set[str] = set()

    for row in rows:
        item = dict(row)
        key = (item["category"], item["title"])
        if key in seen_titles:
            continue
        seen_titles.add(key)
        result[item["category"]].append(item)

    return result


def _fetch_api_fallback(prediction: int) -> dict[str, list[dict[str, Any]]]:
    """Supplement recommendations from Wikipedia REST API when DB coverage is thin."""
    fallback: dict[str, list[dict[str, Any]]] = {"avoid": [], "adapt": []}

    try:
        response = requests.get(API_FALLBACK_URL, timeout=5)
        response.raise_for_status()
        data = response.json()
        summary = data.get("extract", "")

        if summary:
            category = "adapt" if prediction == 1 else "avoid"
            fallback[category].append({
                "category": category,
                "condition_type": "api_fallback",
                "title": "External health reference",
                "description": summary[:500] + ("..." if len(summary) > 500 else ""),
                "priority": 10,
                "source": "Wikipedia API",
            })

        if prediction == 1:
            fallback["avoid"].append({
                "category": "avoid",
                "condition_type": "api_fallback",
                "title": "Delaying medical care",
                "description": "Do not postpone consulting a cardiologist after a positive risk assessment.",
                "priority": 1,
                "source": "Wikipedia API (curated)",
            })
            fallback["adapt"].append({
                "category": "adapt",
                "condition_type": "api_fallback",
                "title": "Learn more from trusted sources",
                "description": "Review evidence-based guidance from organizations like the American Heart Association.",
                "priority": 5,
                "source": "Wikipedia API (curated)",
            })
    except requests.RequestException:
        fallback["adapt"].append({
            "category": "adapt",
            "condition_type": "api_fallback",
            "title": "Consult a healthcare provider",
            "description": "Use this tool for screening support only; always follow professional medical advice.",
            "priority": 1,
            "source": "offline_fallback",
        })

    return fallback


def get_recommendations(features: dict, prediction: int) -> dict[str, Any]:
    conditions = _detect_conditions(features, prediction)
    db_results = _fetch_from_db(conditions)

    min_items = 3
    if len(db_results["avoid"]) < min_items or len(db_results["adapt"]) < min_items:
        api_results = _fetch_api_fallback(prediction)
        for category in ("avoid", "adapt"):
            existing_titles = {item["title"] for item in db_results[category]}
            for item in api_results[category]:
                if item["title"] not in existing_titles:
                    db_results[category].append(item)

    return {
        "conditions_matched": conditions,
        "things_to_avoid": db_results["avoid"],
        "things_to_adapt": db_results["adapt"],
        "source_summary": {
            "database": sum(1 for c in ("avoid", "adapt") for i in db_results[c] if i.get("source") == "clinical_guidelines"),
            "api_supplement": sum(1 for c in ("avoid", "adapt") for i in db_results[c] if i.get("source", "").startswith("Wikipedia") or i.get("source") == "offline_fallback"),
        },
    }


def save_prediction(features: dict, result: dict) -> int:
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO prediction_history (features_json, prediction, probability, risk_level)
        VALUES (?, ?, ?, ?)
        """,
        (
            json.dumps(features),
            result["prediction"],
            result.get("probability"),
            result.get("risk_level"),
        ),
    )
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id
