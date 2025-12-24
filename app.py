"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
A Streamlit application that converts real-time hand gestures into spoken audio.
It utilizes MediaPipe for computer vision and Google TTS for audio synthesis.

Key Features:
- Rotation-invariant gesture recognition (Euclidean geometry).
- Zero-layout-shift audio playback (Absolute Positioning Fix).
- Layout Locking for Images & Scrollbar (Prevents Jitter).

Author: Arshbir Singh
Date: 2025-12-24
Version: 4.0.0 (FINAL STABLE)
"""

import streamlit as st
import numpy as np
from PIL import Image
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
GIF_PATH = "hand_animation.gif" # Optional local file
GIF_URL = "https://mediapipe.dev/images/mobile/hand_tracking_3d_android_gpu.gif" # Fallback

# --- CSS STABILIZATION (The "Rock Solid" Fixes) ---
STABILIZATION_CSS = """
    <style>
        /* 1. FORCE SCROLLBAR VISIBILITY */
        /* Prevents the entire page from shifting Left/Right when content changes height */
        html {
            overflow-y: scroll;
        }

        /* 2. LOCK SIDEBAR IMAGE HEIGHT */
        /* Prevents the sidebar from "popping" open when the GIF loads */
        [data-testid="stSidebar"] [data-testid="stImage"] {
            min-height: 150px;
            transition: none;
        }

        /* 3. LOCK MAIN IMAGE CONTAINER */
        /* Reserves space for the camera feed so it doesn't collapse on refresh */
        div[data-testid="stImage"] {
            min-height: 400px; 
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        /* 4. DISABLE ANIMATIONS */
        /* Stops Streamlit from animating the "Detected" alert box */
        .stAlert { transition: none !important; }
        .element-container { transition: none !important; }

        /* 5. NUCLEAR AUDIO FIX (Absolute Positioning) */
        /* Removes the hidden audio player from the document flow entirely */
        iframe {
            position: fixed !important;
            top: -9999px;
            left: -9999px;
            width: 0px;
            height: 0px;
            border: none;
            display: none;
        }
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
            
            # JavaScript to create an Audio object in memory and play it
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

def render_sidebar() -> None:
    """Renders the sidebar content."""
    with st.sidebar:
        # 1. Logo
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, use_container_width=True)
        else:
            st.warning(f"⚠️ Upload '{LOGO_PATH}'")

        # 2. Animation (Prioritize local file for speed)
        if os.path.exists(GIF_PATH):
            st.image(GIF_PATH, caption="MediaPipe Hand Tracking")
        else:
            st.image(GIF_URL, caption="MediaPipe Hand Tracking (Web)")
        
        # 3. Instructions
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
        # Reserve container space
        result_container = st.container()

    # --- PROCESSING ---
    if input_buffer:
        try:
            image = Image.open(input_buffer).convert("RGB")
            frame = np.array(image)

            gesture_name, annotated_image = classify_gesture(frame)

            with result_container:
                st.image(annotated_image, caption="Computer Vision View", use_container_width=True)

                if gesture_name is None:
                    st.error("⚠️ No hand detected. Please ensure your hand is in frame.")
                elif gesture_name == "UNKNOWN":
                    st.warning("❓ Gesture detected but not recognized.")
                else:
                    st.success(f"### Detected: {gesture_name}")

                    # --- Audio Logic ---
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