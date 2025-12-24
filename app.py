import streamlit as st
import numpy as np
from PIL import Image
import os
import base64
import streamlit.components.v1 as components  # Import for sandbox audio

# Local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="wide"
)

# ---------------- HELPER: SANDBOX AUDIO PLAYER ----------------
# This uses an HTML component with height=0 to ensure NO layout shift
def autoplay_audio(file_path: str):
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        
        sound_html = f"""
            <audio autoplay="true">
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
        """
        # This creates an invisible iframe that cannot push UI elements
        components.html(sound_html, height=0, width=0)

# ---------------- SIDEBAR ----------------
with st.sidebar:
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

# --- COLUMN 2: OUTPUT (PRE-ALLOCATED) ---
with col2:
    st.subheader("2. AI Analysis")
    image_placeholder = st.empty()
    text_placeholder = st.empty()

# --- PROCESSING ---
if input_buffer:
    try:
        image = Image.open(input_buffer).convert("RGB")
        frame = np.array(image)

        # Process
        gesture_name, annotated_image = classify_gesture(frame)

        # --- UPDATE UI ---
        image_placeholder.image(annotated_image, caption="Computer Vision View", use_container_width=True)

        if gesture_name is None:
            text_placeholder.error("⚠️ No hand detected. Please ensure your hand is in frame.")
        elif gesture_name == "UNKNOWN":
            text_placeholder.warning("❓ Gesture detected but not recognized.\nTry: Peace Sign, Thumbs Up, Open Palm, or Fist.")
        else:
            text_placeholder.success(f"### Detected: {gesture_name}")

            # --- AUDIO LOGIC ---
            if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                audio_file = speak(gesture_name)
                st.session_state.last_spoken = gesture_name
                st.session_state.audio_path = audio_file
                
                # --- PLAY AUDIO (SANDBOXED) ---
                # This runs in a hidden iframe, totally separate from your layout
                autoplay_audio(audio_file)

    except Exception as e:
        text_placeholder.error(f"Error processing image: {e}")

else:
    with col2:
        image_placeholder.info("Waiting for input...")