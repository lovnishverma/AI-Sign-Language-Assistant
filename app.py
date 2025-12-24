import streamlit as st
import numpy as np
from PIL import Image
from datetime import datetime

# Assuming these are your local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="centered"
)

# ---------------- SESSION STATE ----------------
for k in ["image", "gesture", "audio"]:
    if k not in st.session_state:
        st.session_state[k] = None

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

# Create tabs to switch between Upload and Camera
tab1, tab2 = st.tabs(["📤 Upload Image", "📷 Use Camera"])

input_buffer = None

with tab1:
    uploaded = st.file_uploader(
        "Upload a clear image of your hand gesture",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded:
        input_buffer = uploaded

with tab2:
    camera_img = st.camera_input("Take a picture")
    if camera_img:
        input_buffer = camera_img

# ---------------- PROCESSING ----------------
process = st.button("▶ Process Gesture", use_container_width=True)

if process:
    if input_buffer is None:
        st.warning("Please upload an image or take a photo first.")
    else:
        # Open image from either source (Upload or Camera)
        image = Image.open(input_buffer).convert("RGB")
        st.session_state.image = image
        
        frame = np.array(image)

        with st.spinner("Analyzing gesture..."):
            st.session_state.gesture = classify_gesture(frame)
        
        with st.spinner("Generating voice output..."):
            st.session_state.audio = speak(st.session_state.gesture)

# ---------------- DISPLAY RESULTS ----------------
if st.session_state.image is not None:
    st.divider()
    st.image(
        st.session_state.image,
        caption="Input Gesture",
        use_column_width=True
    )

if st.session_state.gesture is not None:
    if st.session_state.gesture == "UNKNOWN":
        st.warning("Gesture not recognized. Try another image.")
    else:
        st.success(f"Detected Gesture: **{st.session_state.gesture}**")

if st.session_state.audio is not None:
    st.audio(st.session_state.audio)

# ---------------- RESET ----------------
if st.session_state.image is not None:
    st.divider()
    if st.button("🔄 Start Over"):
        for k in ["image", "gesture", "audio"]:
            st.session_state[k] = None
        st.rerun()

# ---------------- EMPTY STATE ----------------
if st.session_state.image is None:
    st.info("Waiting for image input...")

# ---------------- FOOTER ----------------
year = datetime.now().year
st.markdown(
    f"<hr><p style='text-align:center;font-size:0.85rem;color:#6c757d'>"
    f"© {year} Arshbir Singh · All rights reserved</p>",
    unsafe_allow_html=True
)