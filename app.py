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
# We use this to prevent re-processing the same image repeatedly
if "last_image_id" not in st.session_state:
    st.session_state.last_image_id = None
if "gesture" not in st.session_state:
    st.session_state.gesture = None
if "audio" not in st.session_state:
    st.session_state.audio = None

# ---------------- HEADER ----------------
st.markdown(
    "<h1 style='text-align:center'>🤟 Hand2Voice</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align:center;color:#6c757d'>Hand Gesture to Voice Conversion System</p>",
    unsafe_allow_html=True
)

# ---------------- INPUT SECTION ----------------
st.subheader("📸 Capture or Upload Gesture")

tab1, tab2 = st.tabs(["📤 Upload Image", "📷 Use Camera"])

input_buffer = None
input_source = None

# TAB 1: Upload
with tab1:
    uploaded = st.file_uploader(
        "Upload a clear image of your hand gesture",
        type=["jpg", "jpeg", "png"],
        key="uploader"
    )
    if uploaded:
        input_buffer = uploaded
        input_source = "upload"

# TAB 2: Camera
with tab2:
    camera_img = st.camera_input("Take a picture", key="camera")
    if camera_img:
        input_buffer = camera_img
        input_source = "camera"

# ---------------- AUTO-PROCESSING ----------------
# We process immediately if an image is present
if input_buffer is not None:
    # Convert buffer to image
    image = Image.open(input_buffer).convert("RGB")
    frame = np.array(image)

    # Display the Input Image
    st.divider()
    st.image(image, caption="Input Gesture", use_column_width=True)

    # PROCESSING LOGIC
    # We generate a unique ID for the image to avoid re-running TTS on every refresh
    # For upload: use file ID. For camera: use buffer size/data hash equivalent
    current_image_id = f"{input_source}-{input_buffer.size}"

    # Only run AI + TTS if it's a NEW image
    if st.session_state.last_image_id != current_image_id:
        with st.spinner("Analyzing gesture..."):
            st.session_state.gesture = classify_gesture(frame)
            st.session_state.audio = speak(st.session_state.gesture)
            st.session_state.last_image_id = current_image_id

    # Display Results (retrieved from Session State)
    if st.session_state.gesture:
        if st.session_state.gesture == "UNKNOWN":
            st.warning("Gesture not recognized. Try adjusting your hand.")
        else:
            st.success(f"Detected Gesture: **{st.session_state.gesture}**")
            
    if st.session_state.audio:
        st.audio(st.session_state.audio)

# ---------------- INSTRUCTIONS / RESET ----------------
if input_buffer is None:
    st.info("Waiting for image... (Take a photo or upload file)")

# Reset Logic
if input_source == "upload":
    if st.button("🔄 Clear Upload"):
        st.session_state.last_image_id = None
        st.rerun()
elif input_source == "camera":
    st.caption("To try again, click **'Clear photo'** on the camera above.")

# ---------------- FOOTER ----------------
year = datetime.now().year
st.markdown(
    f"<hr><p style='text-align:center;font-size:0.85rem;color:#6c757d'>"
    f"© {year} Arshbir Singh · All rights reserved</p>",
    unsafe_allow_html=True
)