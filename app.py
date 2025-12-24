"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
A Streamlit application that converts real-time hand gestures into spoken audio.
It utilizes MediaPipe for computer vision and Google TTS for audio synthesis.

Key Features:
- Rotation-invariant gesture recognition (Euclidean geometry).
- Zero-layout-shift audio playback (Pure JavaScript implementation).
- Dual input modes: Camera and File Upload.

Author: Arshbir Singh
Date: 2025-12-24
Version: 2.1.0 (Production Ready)
"""

import streamlit as st
import numpy as np
from PIL import Image
import os
import base64
import streamlit.components.v1 as components
from typing import Optional, Tuple

# --- Local Modules ---
# Ensure these files exist in the same directory
from gesture_classifier import classify_gesture
from tts import speak


# --- Constants & Configuration ---
PAGE_TITLE = "Hand2Voice"
PAGE_ICON = "🤟"
LAYOUT_MODE = "wide"
LOGO_PATH = "NIELIT-LOGO.png"

# Custom CSS to stabilize the layout and prevent "jitter" during updates.
# We enforce a minimum height on the image container to prevent collapse.
STABILIZATION_CSS = """
    <style>
        div[data-testid="stImage"] {
            min-height: 400px; 
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .stAlert {
            transition: none !important;
        }
    </style>
"""


def inject_custom_css() -> None:
    """Injects CSS to stabilize the UI and prevent layout shifts."""
    st.markdown(STABILIZATION_CSS, unsafe_allow_html=True)


def play_audio_js(file_path: str) -> None:
    """
    Plays an audio file using a hidden JavaScript trigger.
    
    Why this is used:
    Standard Streamlit `st.audio` components render an HTML player that takes up space.
    When the player appears/disappears, it shifts the layout, causing "shaking."
    This function executes pure JS in a 0x0 iframe, creating no visual footprint.

    Args:
        file_path (str): Path to the .mp3 file to play.
    """
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            
            # JavaScript to create an Audio object in memory and play it immediately
            js_code = f"""
                <script>
                    var audio = new Audio("data:audio/mp3;base64,{b64}");
                    audio.play();
                </script>
            """
            # Execute JS in a hidden 0x0 pixel iframe
            components.html(js_code, height=0, width=0)
            
    except FileNotFoundError:
        st.error(f"Audio file not found: {file_path}")
    except Exception as e:
        st.error(f"Error playing audio: {e}")


def render_sidebar() -> None:
    """Renders the sidebar with logo, instructions, and credits."""
    with st.sidebar:
        # 1. Branding
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, use_container_width=True)
        else:
            st.warning(f"Logo not found. Please upload '{LOGO_PATH}'")

        # 2. visual Aid
        st.image(
            "https://mediapipe.dev/images/mobile/hand_tracking_3d_android_gpu.gif",
            caption="MediaPipe Hand Tracking"
        )
        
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
    
    # 1. Page Configuration
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout=LAYOUT_MODE
    )
    
    # 2. Initialize UI (CSS & Sidebar)
    inject_custom_css()
    render_sidebar()

    # 3. Main Header
    st.title(f"{PAGE_ICON} {PAGE_TITLE}: AI Sign Language Assistant")
    st.markdown("### Translating Silence into Sound")

    # 4. Layout Setup (Two Columns)
    col1, col2 = st.columns([1, 1])

    # COLUMN 1: INPUT HANDLING
    with col1:
        st.subheader("1. Input Source")
        tab_cam, tab_upload = st.tabs(["📷 Camera", "📂 Upload"])
        
        input_buffer = None
        
        # Camera Tab
        with tab_cam:
            cam_val = st.camera_input("Capture Gesture")
            if cam_val: 
                input_buffer = cam_val
        
        # Upload Tab
        with tab_upload:
            upl_val = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])
            if upl_val: 
                input_buffer = upl_val

    # COLUMN 2: OUTPUT & PROCESSING
    with col2:
        st.subheader("2. AI Analysis")
        # Pre-allocate a container to maintain vertical stability
        result_container = st.container()

    # 5. Core Processing Logic
    if input_buffer:
        try:
            # Image Preprocessing
            image = Image.open(input_buffer).convert("RGB")
            frame = np.array(image)

            # AI Inference
            gesture_name, annotated_image = classify_gesture(frame)

            # Update UI Result Container
            with result_container:
                # Show Computer Vision View
                st.image(
                    annotated_image, 
                    caption="Computer Vision View", 
                    use_container_width=True
                )

                # Show Classification Result
                if gesture_name is None:
                    st.error("⚠️ No hand detected. Please ensure your hand is in frame.")
                elif gesture_name == "UNKNOWN":
                    st.warning("❓ Gesture detected but not recognized.\nTry: Peace Sign, Thumbs Up, Open Palm, or Fist.")
                else:
                    st.success(f"### Detected: {gesture_name}")

                    # Audio Playback Logic
                    # Check Session State to avoid re-playing audio on simple re-renders
                    if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture_name:
                        
                        # Generate Audio
                        audio_file = speak(gesture_name)
                        
                        # Update State
                        st.session_state.last_spoken = gesture_name
                        
                        # Trigger Audio (Invisible JS Player)
                        play_audio_js(audio_file)

        except Exception as e:
            with result_container:
                st.error(f"An unexpected error occurred: {e}")
    else:
        # Default empty state
        with result_container:
            st.info("Waiting for input... Please capture or upload an image.")


if __name__ == "__main__":
    main()