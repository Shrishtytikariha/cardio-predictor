"""Seed SQLite with evidence-based lifestyle recommendations."""

from backend.database import get_connection, init_db

RECOMMENDATIONS = [
    # Heart disease detected — general
    ("avoid", "heart_disease", "Smoking and tobacco", "Avoid smoking and secondhand smoke; tobacco damages blood vessels and raises heart attack risk.", 1),
    ("avoid", "heart_disease", "Excessive salt", "Limit sodium to under 2,300 mg/day (ideally 1,500 mg) to reduce blood pressure strain on the heart.", 1),
    ("avoid", "heart_disease", "Saturated and trans fats", "Avoid fried foods, processed meats, and baked goods high in saturated or trans fats.", 2),
    ("avoid", "heart_disease", "Heavy alcohol use", "Avoid binge drinking; limit alcohol as advised by your doctor.", 3),
    ("avoid", "heart_disease", "Unmanaged stress", "Avoid chronic high stress without coping strategies; stress can trigger cardiac events.", 3),
    ("adapt", "heart_disease", "Heart-healthy diet", "Adopt a Mediterranean-style diet rich in vegetables, fruits, whole grains, legumes, and lean protein.", 1),
    ("adapt", "heart_disease", "Regular moderate exercise", "Aim for 150 minutes/week of moderate aerobic activity (e.g. brisk walking) after medical clearance.", 1),
    ("adapt", "heart_disease", "Medication adherence", "Take prescribed medications consistently and attend follow-up appointments.", 1),
    ("adapt", "heart_disease", "Weight management", "Maintain a healthy BMI through balanced nutrition and regular activity.", 2),
    ("adapt", "heart_disease", "Blood pressure monitoring", "Check blood pressure regularly at home or at clinics and track readings.", 2),
    ("adapt", "heart_disease", "Quality sleep", "Aim for 7–9 hours of sleep per night; poor sleep is linked to cardiovascular risk.", 3),
    # High cholesterol
    ("avoid", "high_cholesterol", "Trans fats and processed snacks", "Avoid margarine, packaged snacks, and fast food that raise LDL cholesterol.", 1),
    ("avoid", "high_cholesterol", "Full-fat dairy and fatty red meat", "Limit cheese, butter, and red meat portions that contribute to high cholesterol.", 2),
    ("adapt", "high_cholesterol", "Soluble fiber intake", "Add oats, beans, lentils, and apples to help lower LDL cholesterol.", 1),
    ("adapt", "high_cholesterol", "Omega-3 rich foods", "Include fatty fish (salmon, mackerel), walnuts, and flaxseed twice weekly.", 2),
    # Hypertension
    ("avoid", "hypertension", "High-sodium processed foods", "Avoid canned soups, pickles, chips, and restaurant meals with hidden salt.", 1),
    ("avoid", "hypertension", "Excess caffeine (if sensitive)", "Limit coffee and energy drinks if they raise your blood pressure.", 3),
    ("adapt", "hypertension", "DASH diet pattern", "Follow DASH: fruits, vegetables, low-fat dairy, and reduced sodium.", 1),
    ("adapt", "hypertension", "Daily walking", "Walk 30 minutes most days to help lower resting blood pressure.", 2),
    # High blood sugar
    ("avoid", "high_blood_sugar", "Refined sugars and sugary drinks", "Avoid soda, sweets, and white bread that spike blood glucose.", 1),
    ("avoid", "high_blood_sugar", "Large portion sizes", "Avoid oversized meals that cause glucose spikes.", 2),
    ("adapt", "high_blood_sugar", "Low glycemic index foods", "Choose whole grains, non-starchy vegetables, and lean proteins.", 1),
    ("adapt", "high_blood_sugar", "Regular meal timing", "Eat balanced meals at consistent times to stabilize blood sugar.", 2),
    # Exercise-induced angina
    ("avoid", "exercise_angina", "Strenuous unsupervised exercise", "Avoid heavy lifting or intense cardio without physician approval.", 1),
    ("avoid", "exercise_angina", "Cold-weather exertion", "Avoid sudden intense activity in very cold conditions without warming up.", 2),
    ("adapt", "exercise_angina", "Supervised cardiac rehab", "Join a cardiac rehabilitation program for safe, guided exercise.", 1),
    ("adapt", "exercise_angina", "Gradual activity increase", "Start with light walking and increase duration slowly under medical guidance.", 2),
    # Abnormal ECG / thallium
    ("avoid", "abnormal_ecg", "Ignoring chest symptoms", "Do not ignore chest pain, palpitations, or shortness of breath—seek care promptly.", 1),
    ("adapt", "abnormal_ecg", "Cardiology follow-up", "Schedule regular cardiology check-ups and stress tests as recommended.", 1),
    # Age-related
    ("adapt", "senior_risk", "Annual health screenings", "Get annual lipid panels, blood pressure checks, and diabetes screening.", 2),
    ("adapt", "senior_risk", "Fall-safe exercise", "Choose low-impact activities like swimming or tai chi to protect joints and heart.", 3),
    # Healthy (no disease detected)
    ("adapt", "healthy", "Maintain current habits", "Continue balanced diet, regular activity, and routine health check-ups.", 1),
    ("adapt", "healthy", "Preventive screenings", "Schedule periodic blood pressure and cholesterol checks even without symptoms.", 2),
    ("avoid", "healthy", "Complacency", "Avoid assuming low risk means no need for healthy lifestyle choices.", 3),
]


def seed_recommendations(force: bool = False) -> int:
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    count = cursor.execute("SELECT COUNT(*) FROM recommendations").fetchone()[0]
    if count > 0 and not force:
        conn.close()
        return count

    if force:
        cursor.execute("DELETE FROM recommendations")

    cursor.executemany(
        """
        INSERT INTO recommendations (category, condition_type, title, description, priority, source)
        VALUES (?, ?, ?, ?, ?, 'clinical_guidelines')
        """,
        RECOMMENDATIONS,
    )
    conn.commit()
    inserted = cursor.execute("SELECT COUNT(*) FROM recommendations").fetchone()[0]
    conn.close()
    return inserted


if __name__ == "__main__":
    total = seed_recommendations(force=True)
    print(f"Seeded {total} recommendations.")
