import streamlit as st
import cv2
import numpy as np

# -------------------------------
# Page Configuration
# -------------------------------
st.set_page_config(
    page_title="Hand2Voice",
    layout="wide"
)

st.title("🤚 Hand2Voice")
st.subheader("Hand Gestures to Speech Interface")

# -------------------------------
# Layout
# -------------------------------
col1, col2 = st.columns(2)

# -------------------------------
# Camera Section (Left)
# -------------------------------
with col1:
    st.markdown("### 📷 Camera Input")
    image = st.camera_input("Capture hand gesture")

# -------------------------------
# Text Section (Right)
# -------------------------------
with col2:
    st.markdown("### 📝 Recognized Text")
    st.markdown(
        "<h2>HELLO <span style='background-color:yellow;'>HOW</span> ARE YOU</h2>",
        unsafe_allow_html=True
    )

    st.markdown("### 🔊 Spoken Output")
    st.info("Currently speaking: HOW")

# -------------------------------
# Status
# -------------------------------
st.markdown("---")
st.success("Capture an image of your hand to begin")
