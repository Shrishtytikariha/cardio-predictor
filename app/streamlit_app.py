"""Heart Disease Prediction Web App"""

import os
import sys
import tempfile

import streamlit as st

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from backend.predict import predict
from backend.recommendations import (
    get_recommendations,
    save_prediction,
)
from backend.seed_data import seed_recommendations
from backend.face_analysis import FaceAnalyzer
from backend.voice_analysis import VoiceAnalyzer


# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="Heart Disease Prediction",
    page_icon="❤️",
    layout="wide"
)

seed_recommendations()

# -----------------------------
# CUSTOM CSS
# -----------------------------

st.markdown("""
<style>

/* Google Font */
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap');

html, body, [class*="css"]{
    font-family:'Poppins',sans-serif;
}

/* Background */
.stApp{
    background:#F7F1EB;
}

/* Main container */
.block-container{
    padding-top:2rem;
    padding-bottom:2rem;
}

/* Title */
h1{
    text-align:center;
    color:#9E5B6F;
    font-size:42px;
    font-weight:700;
}

/* Headers */
h2,h3{
    color:#7C5A62;
    font-weight:600;
}

/* Labels */
label{
    color:#5F4B4B !important;
    font-weight:500;
}

/* Input boxes */
.stNumberInput,
.stSelectbox{
    border-radius:12px;
}

/* Text input area */
div[data-baseweb="input"]{
    background:white;
    border:1px solid #E6D6D2;
    border-radius:12px;
}

/* Selectbox */
div[data-baseweb="select"]{
    background:blue;
    border-radius:12px;
}

/* File uploader */
section[data-testid="stFileUploader"]{
    background:#FFF8F6;
    border:2px dashed #D8B4A6;
    border-radius:15px;
    padding:12px;
}

/* Button */
.stButton>button{
    width:100%;
    background:#C68484;
    color:white;
    border:none;
    border-radius:15px;
    padding:14px;
    font-size:18px;
    font-weight:600;
    transition:0.3s;
}

.stButton>button:hover{
    background:#A65D6D;
    transform:translateY(-2px);
}

/* Metrics */
div[data-testid="metric-container"]{
    background:white;
    border:1px solid #E8D8D3;
    border-radius:16px;
    padding:18px;
    box-shadow:0 4px 15px rgba(0,0,0,0.05);
}

/* Expanders */
.streamlit-expanderHeader{
    background:#FFF8F6;
    border-radius:10px;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background:#F3E5DF;
}

/* Divider */
hr{
    border:1px solid #E5D2CB;
}

/* Success */
.stSuccess{
    border-radius:12px;
}

/* Error */
.stError{
    border-radius:12px;
}

/* Info */
.stInfo{
    border-radius:12px;
}

</style>
""", unsafe_allow_html=True)
# -----------------------------
# TITLE
# -----------------------------

st.title("Heart Disease Prediction")

st.write(
    "Enter patient information to predict heart disease risk."
)

# -----------------------------
# INPUTS
# -----------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Patient Information")

    age = st.number_input(
        "Age",
        1,
        120,
        55
    )

    sex = st.selectbox(
        "Sex",
        [0,1],
        format_func=lambda x:"Male" if x==0 else "Female"
    )

    cp = st.selectbox(
        "Chest Pain Type",
        [0,1,2,3],
        format_func=lambda x:[
            "Typical Angina",
            "Atypical Angina",
            "Non-anginal Pain",
            "Asymptomatic"
        ][x]
    )

    trestbps = st.number_input(
        "Resting Blood Pressure",
        80,
        250,
        130
    )

    chol = st.number_input(
        "Cholesterol",
        100,
        600,
        250
    )

    fbs = st.selectbox(
        "Fasting Blood Sugar >120",
        [0,1],
        format_func=lambda x:"No" if x==0 else "Yes"
    )

with col2:

    st.subheader("Clinical Results")

    restecg = st.selectbox(
        "Rest ECG",
        [0,1,2],
        format_func=lambda x:[
            "Normal",
            "ST-T abnormality",
            "LV Hypertrophy"
        ][x]
    )

    thalach = st.number_input(
        "Maximum Heart Rate",
        60,
        220,
        150
    )

    exang = st.selectbox(
        "Exercise Angina",
        [0,1],
        format_func=lambda x:"No" if x==0 else "Yes"
    )

    oldpeak = st.number_input(
        "Old Peak",
        0.0,
        10.0,
        1.0
    )

    slope = st.selectbox(
        "Slope",
        [0,1,2],
        format_func=lambda x:[
            "Upsloping",
            "Flat",
            "Downsloping"
        ][x]
    )

    ca = st.number_input(
        "Major Vessels",
        0,
        4,
        0
    )

    thal = st.selectbox(
        "Thal",
        [0,1,2,3],
        format_func=lambda x:[
            "Normal",
            "Fixed Defect",
            "Reversible Defect",
            "Unknown"
        ][x]
    )

st.divider()

# -----------------------------
# VOICE
# -----------------------------

st.subheader("Voice Biomarker")

uploaded_audio = st.file_uploader(
    "Upload Voice (.wav)",
    type=["wav"]
)

# -----------------------------
# FACE
# -----------------------------

st.subheader("Face Colour Analysis")

uploaded_face = st.file_uploader(
    "Upload Face Image",
    type=["jpg","jpeg","png"]
)

# -----------------------------
# BUTTON
# -----------------------------

predict_button = st.button(
    "Predict Heart Disease",
    use_container_width=True,
    type="primary"
)
# ----------------------------------------------------
# HEART DISEASE PREDICTION
# ----------------------------------------------------

if predict_button:

    features = {
        "age": age,
        "sex": sex,
        "cp": cp,
        "trestbps": trestbps,
        "chol": chol,
        "fbs": fbs,
        "restecg": restecg,
        "thalach": thalach,
        "exang": exang,
        "oldpeak": oldpeak,
        "slope": slope,
        "ca": ca,
        "thal": thal,
    }

    voice_result = None

    # -----------------------
    # Voice Analysis
    # -----------------------

    if uploaded_audio is not None:

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(uploaded_audio.read())
            temp_audio = tmp.name

        analyzer = VoiceAnalyzer()
        voice_result = analyzer.analyze(temp_audio)

    # -----------------------
    # Heart Prediction
    # -----------------------

    with st.spinner("Analyzing..."):

        result = predict(features)

        recs = get_recommendations(
            features,
            result["prediction"]
        )

        save_prediction(features, result)

    st.divider()

    if result["prediction"] == 1:

        st.error(
            f"❤️ {result['label']}\n\n"
            f"Risk Probability : {result['probability']:.1%}"
        )

    else:

        st.success(
            f"💚 {result['label']}\n\n"
            f"Risk Probability : {result['probability']:.1%}"
        )

    st.info(
        f"Risk Level : {result['risk_level']}"
    )

    st.subheader("✅ Lifestyle Recommendations")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 🚫 Avoid")

        for item in recs["things_to_avoid"]:

            st.write("•", item["title"])

    with col2:

        st.markdown("### ✅ Adapt")

        for item in recs["things_to_adapt"]:

            st.write("•", item["title"])
# ----------------------------------------------------
# VOICE RESULT
# ----------------------------------------------------

    if voice_result is not None:

        st.divider()
        st.subheader("🎤 Voice Biomarker Analysis")

        st.audio(uploaded_audio)

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Average Pitch", f"{voice_result['pitch']} Hz")
            st.metric("Voice Energy", voice_result["energy"])

        with col2:
            st.metric("Speech Tempo", f"{voice_result['tempo']} BPM")
            st.metric("Stress Level", voice_result["stress_level"])

        st.progress(voice_result["score"] / 100)

        st.success(
            f"Voice Health Score : {voice_result['score']}/100"
        )

# ----------------------------------------------------
# FACE ANALYSIS
# ----------------------------------------------------

    if uploaded_face is not None:

        st.divider()
        st.subheader("📷 Face Colour Analysis")

        face_analyzer = FaceAnalyzer()

        with st.spinner("Analyzing Face..."):

            face_result = face_analyzer.analyze(uploaded_face)

        if face_result["success"]:

            st.image(
                face_result["face"],
                caption="Detected Face",
                use_container_width=True
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Blood Circulation",
                    face_result["circulation"]
                )

            with col2:
                st.metric(
                    "Face Health Score",
                    face_result["score"]
                )

            st.write("### Average Skin Colour")

            st.write(f"🔴 Red : {face_result['red']}")
            st.write(f"🟢 Green : {face_result['green']}")
            st.write(f"🔵 Blue : {face_result['blue']}")

        else:

            st.error(face_result["message"])

# ----------------------------------------------------
# OVERALL HEALTH SCORE
# ----------------------------------------------------

    st.divider()
    st.subheader("❤️ Overall Cardiac Health Score")

    ml_score = int((1 - result["probability"]) * 100)

    if result["prediction"] == 1:
        ml_score = int(result["probability"] * 100)

    voice_score = 80

    if voice_result is not None:
        voice_score = voice_result["score"]

    face_score = 80

    if uploaded_face is not None and face_result["success"]:
        face_score = face_result["score"]

    overall_score = int(
        (0.6 * ml_score) +
        (0.2 * face_score) +
        (0.2 * voice_score)
    )

    st.progress(overall_score / 100)

    if overall_score >= 80:

        st.success(f"Overall Health Score : {overall_score}/100")

    elif overall_score >= 60:

        st.warning(f"Overall Health Score : {overall_score}/100")

    else:

        st.error(f"Overall Health Score : {overall_score}/100")