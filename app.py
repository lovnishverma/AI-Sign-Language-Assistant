import streamlit as st
import numpy as np
from PIL import Image
import os
import base64

# Local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="wide"
)

# ---------------- HELPER: SHAKE-PROOF AUDIO PLAYER ----------------
def autoplay_audio(file_path: str):
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        # We wrap the audio in a div with strict 0 height and hidden overflow
        # This prevents the browser from adding any "ghost" padding
        md = f"""
            <div style="padding:0; margin:0; height:0; width:0; overflow:hidden; display:none;">
                <audio autoplay>
                <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
                </audio>
            </div>
            """
        st.markdown(md, unsafe_allow_html=True)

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

# --- COLUMN 2: OUTPUT (PRE-ALLOCATED PLACEHOLDERS) ---
with col2:
    st.subheader("2. AI Analysis")
    # We create empty containers FIRST. This reserves the layout structure.
    # The app will update these containers instead of redrawing the whole column.
    image_placeholder = st.empty()
    text_placeholder = st.empty()
    audio_placeholder = st.empty() # Invisible container for sound

# --- PROCESSING ---
if input_buffer:
    try:
        image = Image.open(input_buffer).convert("RGB")
        frame = np.array(image)

        # Process
        gesture_name, annotated_image = classify_gesture(frame)

        # --- UPDATE PLACEHOLDERS (NO LAYOUT SHIFT) ---
        
        # 1. Update Image
        image_placeholder.image(annotated_image, caption="Computer Vision View", use_container_width=True)

        # 2. Update Text
        if gesture_name is None:
            text_placeholder.error("⚠️ No hand detected. Please ensure your hand is in frame.")
        elif gesture_name == "UNKNOWN":
            text_placeholder.warning("❓ Gesture detected but not recognized.\nTry: Peace Sign, Thumbs Up, Open Palm, or Fist.")
        else:
            text_placeholder.success(f"### Detected: {gesture_name}")

            # 3. Handle Audio (Logic Only)
            if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                audio_file = speak(gesture_name)
                st.session_state.last_spoken = gesture_name
                st.session_state.audio_path = audio_file
                
                # 4. Inject Audio into the INVISIBLE placeholder
                # This ensures the audio code doesn't touch the visible image/text areas
                with audio_placeholder:
                    autoplay_audio(audio_file)

    except Exception as e:
        text_placeholder.error(f"Error processing image: {e}")

else:
    # Default state if no image
    with col2:
        image_placeholder.info("Waiting for input...")