import streamlit as st
import cv2
import numpy as np
import json
from PIL import Image

from gesture_classifier import classify_gesture
from tts import speak

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    layout="wide"
)

st.title("🤟 Hand2Voice")
st.write("Hand Gesture to Voice Conversion (Camera Supported on HF)")

# ---------------- LOAD RULES ----------------
@st.cache_data
def load_gestures():
    with open("gesture_rules.json", "r") as f:
        return json.load(f)["gestures"]

GESTURES = load_gestures()

# ---------------- CAMERA INPUT ----------------
camera_image = st.camera_input("Capture a hand gesture")

if camera_image is not None:
    # Convert camera bytes to OpenCV image
    image = Image.open(camera_image).convert("RGB")
    frame = np.array(image)

    st.image(image, caption="Captured Image", use_column_width=True)

    # Gesture classification
    gesture = classify_gesture(frame)

    st.success(f"Detected Gesture: {gesture}")

    # Text-to-speech
    audio_file = speak(gesture)
    st.audio(audio_file)

else:
    st.info("Use the camera to capture a hand gesture.")
