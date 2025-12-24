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
st.write("Hand Gesture to Voice Conversion (Hugging Face Compatible)")

# ---------------- LOAD RULES ----------------
@st.cache_data
def load_gestures():
    with open("gesture_rules.json", "r") as f:
        return json.load(f)["gestures"]

GESTURES = load_gestures()

# ---------------- UI ----------------
uploaded = st.file_uploader(
    "Upload a hand gesture image",
    type=["jpg", "jpeg", "png"]
)

if uploaded:
    image = Image.open(uploaded).convert("RGB")
    frame = np.array(image)

    st.image(image, caption="Uploaded Image", use_column_width=True)

    gesture = classify_gesture(frame)

    st.success(f"Detected Gesture: {gesture}")

    audio_file = speak(gesture)
    st.audio(audio_file)

else:
    st.info("Please upload an image to begin.")
