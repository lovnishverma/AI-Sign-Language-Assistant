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

# ---------------- SESSION STATE INIT ----------------
if "image" not in st.session_state:
    st.session_state.image = None
if "gesture" not in st.session_state:
    st.session_state.gesture = None
if "audio" not in st.session_state:
    st.session_state.audio = None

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

# ---------------- CAMERA INPUT ----------------
st.subheader("📷 Capture Gesture")

camera_image = st.camera_input("Take a photo of your hand gesture")

if camera_image is not None:
    # Persist image
    image = Image.open(camera_image).convert("RGB")
    st.session_state.image = image

    frame = np.array(image)

    with st.spinner("Analyzing gesture..."):
        gesture = classify_gesture(frame)
        st.session_state.gesture = gesture

    with st.spinner("Generating voice output..."):
        audio_file = speak(gesture)
        st.session_state.audio = audio_file

# ---------------- DISPLAY RESULTS ----------------
if st.session_state.image is not None:
    st.image(
        st.session_state.image,
        caption="Captured Gesture",
        use_column_width=True
    )

if st.session_state.gesture is not None:
    st.success(f"Detected Gesture: **{st.session_state.gesture}**")

if st.session_state.audio is not None:
    st.audio(st.session_state.audio)

# ---------------- EMPTY STATE ----------------
if st.session_state.image is None:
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
