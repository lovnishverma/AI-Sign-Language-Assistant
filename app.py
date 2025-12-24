"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
A Streamlit application that converts real-time hand gestures into spoken audio.
It utilizes MediaPipe for computer vision and Google TTS for audio synthesis.

Key Features:
- Rotation-invariant gesture recognition (Euclidean geometry).
- Zero-layout-shift audio playback (Absolute Positioning + CSS Hiding).
- Pixel-Perfect Status Box (Prevents Vertical Jitter).

Author: Arshbir Singh
Date: 2025-12-24
Version: 5.0.0 (Nuclear Stability)
"""

import streamlit as st
import numpy as np
from PIL import Image, ImageOps
import os
import base64
import streamlit.components.v1 as components

# --- Local Modules ---
from gesture_classifier import classify_gesture
from tts import speak

# --- Constants & Configuration ---
PAGE_TITLE = "Hand2Voice"
PAGE_ICON = "🤟"
LAYOUT_MODE = "wide"
LOGO_PATH = "NIELIT-LOGO.png"
GIF_PATH = "hand_animation.gif" # Ensure this file exists
GIF_URL = "https://mediapipe.dev/images/mobile/hand_tracking_3d_android_gpu.gif"

# --- CSS STABILIZATION (The Fix) ---
STABILIZATION_CSS = """
    <style>
        /* 1. FORCE SCROLLBAR VISIBILITY */
        /* Stops "Left-Right" jumping when content length changes */
        html { overflow-y: scroll; }

        /* 2. LOCK IMAGE HEIGHTS */
        /* Forces image containers to hold their ground */
        [data-testid="stSidebar"] [data-testid="stImage"] { min-height: 150px; }
        div[data-testid="stImage"] { min-height: 400px; display: flex; align-items: center; justify-content: center; }
        
        /* 3. NUCLEAR AUDIO HIDING */
        /* This hides the ENTIRE container that holds the audio player */
        /* The :has() selector ensures the wrapper div is also 0px high */
        .element-container:has(iframe) {
            display: none !important;
        }
        
        /* 4. REMOVE DEFAULT PADDING */
        .block-container { padding-top: 2rem; }
    </style>
"""

def inject_custom_css() -> None:
    """Injects CSS to stabilize the UI."""
    st.markdown(STABILIZATION_CSS, unsafe_allow_html=True)

def play_audio_js(file_path: str) -> None:
    """Plays audio using a hidden JS trigger with zero layout footprint."""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            
            js_code = f"""
                <script>
                    var audio = new Audio("data:audio/mp3;base64,{b64}");
                    audio.play();
                </script>
            """
            components.html(js_code, height=0, width=0)
            
    except FileNotFoundError:
        st.error(f"Audio file not found: {file_path}")
    except Exception as e:
        st.error(f"Error playing audio: {e}")

def render_custom_status(text: str, bg_color: str, icon: str) -> None:
    """
    Renders a status message with FIXED height to prevent vertical shaking.
    We use HTML instead of st.success/st.error to guarantee exact pixel dimensions.
    """
    st.markdown(f"""
        <div style="
            background-color: {bg_color};
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 10px;
            font-size: 18px;
            font-weight: bold;
            display: flex;
            align-items: center;
            border: 1px solid #c3e6cb;
        ">
            <span style="font-size: 24px; margin-right: 10px;">{icon}</span>
            {text}
        </div>
    """, unsafe_allow_html=True)

def render_sidebar() -> None:
    """Renders the sidebar content."""
    with st.sidebar:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, use_container_width=True)
        else:
            st.warning(f"⚠️ Upload '{LOGO_PATH}'")

        # Animation (Prioritize local file)
        if os.path.exists(GIF_PATH):
            st.image(GIF_PATH, caption="MediaPipe Hand Tracking")
        else:
            st.image(GIF_URL, caption="MediaPipe Hand Tracking (Web)")
        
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

def main() -> None:
    """Main application execution flow."""
    st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout=LAYOUT_MODE)
    inject_custom_css()
    render_sidebar()

    st.title(f"{PAGE_ICON} {PAGE_TITLE}: AI Sign Language Assistant")
    st.markdown("### Translating Silence into Sound")

    col1, col2 = st.columns([1, 1])

    # --- INPUT ---
    with col1:
        st.subheader("1. Input Source")
        tab_cam, tab_upload = st.tabs(["📷 Camera", "📂 Upload"])
        
        input_buffer = None
        with tab_cam:
            cam_val = st.camera_input("Capture Gesture")
            if cam_val: input_buffer = cam_val
        with tab_upload:
            upl_val = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])
            if upl_val: input_buffer = upl_val

    # --- OUTPUT ---
    with col2:
        st.subheader("2. AI Analysis")
        result_container = st.container()

    # --- PROCESSING ---
    if input_buffer:
        try:
            image = Image.open(input_buffer).convert("RGB")
            
            # RESIZE IMAGE TO FIXED DIMENSIONS
            # This prevents shaking if the webcam aspect ratio glitches slightly
            image = ImageOps.fit(image, (640, 480), method=Image.Resampling.LANCZOS)
            frame = np.array(image)

            gesture_name, annotated_image = classify_gesture(frame)

            with result_container:
                # 1. Display Image
                st.image(annotated_image, caption="Computer Vision View", use_container_width=True)

                # 2. Display Status (Using Custom Fixed-Height Box)
                if gesture_name is None:
                    # Red Box
                    render_custom_status("No hand detected. Place hand in frame.", "#f8d7da", "⚠️")
                elif gesture_name == "UNKNOWN":
                    # Yellow Box
                    render_custom_status("Gesture detected but not recognized.", "#fff3cd", "❓")
                else:
                    # Green Box
                    render_custom_status(f"Detected: {gesture_name}", "#d4edda", "✅")

                    # 3. Audio Logic
                    if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                        audio_file = speak(gesture_name)
                        st.session_state.last_spoken = gesture_name
                        play_audio_js(audio_file)

        except Exception as e:
            with result_container:
                st.error(f"Error: {e}")
    else:
        with result_container:
            st.info("Waiting for input...")

if __name__ == "__main__":
    main()