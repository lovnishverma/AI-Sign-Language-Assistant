import streamlit as st
import numpy as np
from PIL import Image
import os
import base64
import streamlit.components.v1 as components

# Local modules
from gesture_classifier import classify_gesture
from tts import speak

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Hand2Voice",
    page_icon="🤟",
    layout="wide"
)

# ---------------- CSS: STABILIZE LAYOUT ----------------
# This CSS ensures the result containers have a fixed minimum height
# so they don't "collapse" and "expand" rapidly during updates.
st.markdown("""
    <style>
        div[data-testid="stImage"] {
            min-height: 400px; /* Reserves space for the image */
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .stAlert {
            transition: none !important; /* Disables animation */
        }
    </style>
""", unsafe_allow_html=True)

# ---------------- HELPER: PURE JS AUDIO (NO HTML ELEMENTS) ----------------
def play_audio_js(file_path: str):
    """
    Plays audio using pure JavaScript.
    This creates NO visual elements (frames, players) on the page,
    eliminating the "shake" caused by loading HTML tags.
    """
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        
        # Javascript to create an Audio object in memory and play it
        js_code = f"""
            <script>
                var audio = new Audio("data:audio/mp3;base64,{b64}");
                audio.play();
            </script>
        """
        # Execute JS in a hidden 0x0 iframe
        components.html(js_code, height=0, width=0)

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
    
    # We use a container to keep structure stable
    result_container = st.container()

# --- PROCESSING ---
if input_buffer:
    try:
        image = Image.open(input_buffer).convert("RGB")
        frame = np.array(image)

        # Process
        gesture_name, annotated_image = classify_gesture(frame)

        # --- UPDATE UI ---
        with result_container:
            # Display Image
            st.image(annotated_image, caption="Computer Vision View", use_container_width=True)

            # Display Text
            if gesture_name is None:
                st.error("⚠️ No hand detected. Please ensure your hand is in frame.")
            elif gesture_name == "UNKNOWN":
                st.warning("❓ Gesture detected but not recognized.\nTry: Peace Sign, Thumbs Up, Open Palm, or Fist.")
            else:
                st.success(f"### Detected: {gesture_name}")

                # --- AUDIO LOGIC (JavaScript Trigger) ---
                if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                    audio_file = speak(gesture_name)
                    st.session_state.last_spoken = gesture_name
                    
                    # Call the JS player
                    # We place this INSIDE the sidebar logic or at the very end to avoid main UI redraws
                    # But components.html(height=0) is safe anywhere now because it contains NO visible tags.
                    play_audio_js(audio_file)

    except Exception as e:
        with result_container:
            st.error(f"Error processing image: {e}")

else:
    with result_container:
        st.info("Waiting for input...")