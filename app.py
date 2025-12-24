import streamlit as st
import cv2
import numpy as np
import json
from PIL import Image
from datetime import datetime

from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------
st.markdown(
    """
    <style>
        .main-title {
            font-size: 2.2rem;
            font-weight: 700;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #6c757d;
            margin-bottom: 1.5rem;
        }
        .card {
            padding: 1.2rem;
            border-radius: 12px;
            background-color: #f8f9fa;
            margin-bottom: 1rem;
        }
        footer {
            visibility: hidden;
        }
        .footer {
            text-align: center;
            font-size: 0.85rem;
            color: #6c757d;
            margin-top: 3rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- HEADER ----------------
st.markdown('<div class="main-title">🤟 Hand2Voice</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Hand Gesture to Voice Conversion System</div>',
    unsafe_allow_html=True
)

# ---------------- LOAD GESTURES ----------------
@st.cache_data
def load_gestures():
    with open("gesture_rules.json", "r") as f:
        return json.load(f)["gestures"]

GESTURES = load_gestures()

# ---------------- INSTRUCTIONS ----------------
with st.container():
    st.markdown(
        """
        <div class="card">
        <strong>How to use:</strong>
        <ol>
            <li>Allow camera access when prompted</li>
            <li>Show a clear hand gesture</li>
            <li>Capture the image</li>
            <li>Listen to the detected gesture as voice output</li>
        </ol>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------- CAMERA INPUT ----------------
st.subheader("📷 Capture Gesture")

camera_image = st.camera_input("Take a photo of your hand gesture")

if camera_image is not None:
    image = Image.open(camera_image).convert("RGB")
    frame = np.array(image)

    st.image(image, caption="Captured Gesture", use_column_width=True)

    with st.spinner("Analyzing gesture..."):
        gesture = classify_gesture(frame)

    st.success(f"Detected Gesture: **{gesture}**")

    with st.spinner("Generating voice output..."):
        audio_file = speak(gesture)

    st.audio(audio_file)

else:
    st.info("Waiting for camera input...")

# ---------------- FOOTER ----------------
current_year = datetime.now().year
st.markdown(
    f"""
    <div class="footer">
        © {current_year} Arshbir Singh · All rights reserved
    </div>
    """,
    unsafe_allow_html=True
)
