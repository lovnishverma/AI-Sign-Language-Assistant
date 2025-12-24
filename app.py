import streamlit as st
import numpy as np
from PIL import Image
from datetime import datetime

# Local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="centered"
)

# ---------------- SESSION STATE ----------------
if "last_image_id" not in st.session_state:
    st.session_state.last_image_id = None
if "gesture" not in st.session_state:
    st.session_state.gesture = None
if "audio" not in st.session_state:
    st.session_state.audio = None

# ---------------- HEADER ----------------
st.markdown("<h1 style='text-align:center'>🤟 Hand2Voice</h1>", unsafe_allow_html=True)

# ---------------- INPUT SECTION ----------------
st.subheader("📸 Capture or Upload Gesture")

tab1, tab2 = st.tabs(["📤 Upload Image", "📷 Use Camera"])

input_buffer = None
input_source = None

# TAB 1: Upload
with tab1:
    uploaded = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"], key="uploader")
    if uploaded:
        input_buffer = uploaded
        input_source = "upload"

# TAB 2: Camera
with tab2:
    camera_img = st.camera_input("Take a picture", key="camera")
    if camera_img:
        input_buffer = camera_img
        input_source = "camera"

# ---------------- AUTO-PROCESSING (NO BUTTON) ----------------
if input_buffer is not None:
    # 1. Convert buffer to image
    image = Image.open(input_buffer).convert("RGB")
    frame = np.array(image)

    # 2. Generate a unique ID for this specific image
    # (Prevents running AI twice on the same photo)
    current_image_id = f"{input_source}-{input_buffer.size}"

    # 3. Only Process if it's a NEW image
    if st.session_state.last_image_id != current_image_id:
        with st.spinner("Analyzing gesture..."):
            st.session_state.gesture = classify_gesture(frame)
            st.session_state.audio = speak(st.session_state.gesture)
            st.session_state.last_image_id = current_image_id

    # 4. Display Results
    st.divider()
    st.image(image, caption="Captured Gesture", width=300)
    
    if st.session_state.gesture:
        if st.session_state.gesture == "UNKNOWN":
            st.warning("Gesture not recognized. Try showing your hand clearly.")
        else:
            st.success(f"Detected Gesture: **{st.session_state.gesture}**")
            
    if st.session_state.audio:
        st.audio(st.session_state.audio)

else:
    st.info("Waiting for image... Take a photo or upload a file.")

# ---------------- FOOTER ----------------
st.markdown("<hr><p style='text-align:center;color:grey'>© 2025 Arshbir Singh</p>", unsafe_allow_html=True)