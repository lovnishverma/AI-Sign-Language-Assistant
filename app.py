import streamlit as st
import numpy as np
from PIL import Image
import os

# Local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="wide"
)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    # --- LOGO SECTION ---
    if os.path.exists("NIELIT-LOGO.png"):
        st.image("NIELIT-LOGO.png", use_container_width=True)
    else:
        st.warning("Logo not found. Upload 'NIELIT-LOGO.png'")

    st.image("https://mediapipe.dev/images/mobile/hand_tracking_3d_android_gpu.gif")
    
    st.title("How to use")
    st.markdown("""
    1. **Enable Camera** or **Upload Image**.
    2. Show a hand gesture clearly.
    3. The AI will detect the gesture and speak it out!
    
    **Supported Gestures:**
    - ✋ Hello
    - ✌️ Peace
    - ✊ No (Fist)
    - 🤘 Rock On
    - 👌 OK
    - 👆 Pointing / Yes
    """)
    
    st.divider()
    st.markdown("Developed by **Arshbir Singh**")
    
    # --- AUDIO PLAYER (HIDDEN HERE TO PREVENT SHAKING) ---
    # We create a placeholder in the sidebar for the audio player
    # so it doesn't push the main UI elements up and down.
    audio_placeholder = st.empty()

# ---------------- MAIN UI ----------------
st.title("🤟 Hand2Voice: AI Sign Language Assistant")
st.markdown("### Translating Silence into Sound")

col1, col2 = st.columns([1, 1])

# --- COLUMN 1: INPUT ---
with col1:
    st.subheader("1. Input Source")
    tab1, tab2 = st.tabs(["📷 Camera", "📂 Upload"])
    
    input_buffer = None
    with tab1:
        cam = st.camera_input("Capture Gesture")
        if cam: input_buffer = cam
    with tab2:
        upl = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])
        if upl: input_buffer = upl

# --- PROCESSING ---
if input_buffer:
    try:
        # Load Image
        image = Image.open(input_buffer).convert("RGB")
        frame = np.array(image)

        # Process with AI
        gesture_name, annotated_image = classify_gesture(frame)

        # --- COLUMN 2: OUTPUT ---
        with col2:
            st.subheader("2. AI Analysis")
            
            # Display image
            st.image(annotated_image, caption="Computer Vision View", use_container_width=True)

            st.divider()

            if gesture_name is None:
                st.error("⚠️ No hand detected. Please ensure your hand is in frame.")
            elif gesture_name == "UNKNOWN":
                st.warning("❓ Gesture detected but not recognized.")
                st.info("Try: Peace Sign, Thumbs Up, Open Palm, or Fist.")
            else:
                st.success(f"### Detected: {gesture_name}")
                
                # --- AUDIO HANDLING ---
                # Check if we need to generate new audio
                if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                    # Removed st.spinner to prevent layout jump
                    audio_file = speak(gesture_name)
                    st.session_state.last_spoken = gesture_name
                    st.session_state.audio_path = audio_file
                
                # --- PLAY AUDIO (IN SIDEBAR) ---
                # We render the audio player in the sidebar placeholder we created earlier
                if "audio_path" in st.session_state:
                    with audio_placeholder:
                        st.audio(st.session_state.audio_path, format="audio/mp3", autoplay=True)

    except Exception as e:
        st.error(f"Error processing image: {e}")

else:
    with col2:
        st.info("Waiting for input...")
        st.markdown("Please use the camera or upload an image to begin.")