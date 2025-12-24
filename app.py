"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
Version: 7.0.0 (Cached & Locked)
Author: Arshbir Singh

Changelog:
- Added @st.cache_data for zero-latency image rendering.
- Implemented "Off-Screen Iframe" audio player (most stable method).
- Added global Scrollbar Lock to prevent horizontal jitter.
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

# --- Constants ---
PAGE_TITLE = "Hand2Voice"
PAGE_ICON = "🤟"
LAYOUT = "wide"
LOGO_FILE = "NIELIT-LOGO.png"
GIF_FILE = "hand_animation.gif"
GIF_URL = "https://mediapipe.dev/images/mobile/hand_tracking_3d_android_gpu.gif"

# --- 1. CSS STABILIZATION ---
STABILIZATION_CSS = """
    <style>
        /* A. FORCE SCROLLBAR (Prevents Left/Right Jitter) */
        html { overflow-y: scroll; }

        /* B. LOCK SIDEBAR IMAGES (Prevents Vertical Flicker) */
        /* Targets the container holding the Logo and GIF */
        [data-testid="stSidebar"] [data-testid="stImage"] {
            min-height: 100px; /* Reserves space instantly */
            transition: none;
        }

        /* C. LOCK MAIN CAMERA VIEW */
        div[data-testid="stImage"] {
            min-height: 400px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        /* D. HIDE AUDIO IFRAME COMPLETELY */
        iframe[title="streamlit.components.v1.components.html"] {
            position: fixed;
            top: -10000px;
            left: -10000px;
            width: 0;
            height: 0;
            border: none;
            display: none;
        }

        /* E. CLEANUP ALERTS */
        .stAlert { transition: none !important; }
        .block-container { padding-top: 2rem; }
    </style>
"""

# --- 2. CACHED ASSET LOADING (The Anti-Flicker Fix) ---
@st.cache_data
def load_image_from_disk(file_path):
    """Loads an image from disk ONCE. Subsequent calls use RAM."""
    if os.path.exists(file_path):
        return Image.open(file_path)
    return None

def inject_css():
    st.markdown(STABILIZATION_CSS, unsafe_allow_html=True)

def play_audio_iframe(file_path):
    """
    Plays audio using a hidden off-screen iframe.
    This is the most robust method for modern browsers.
    """
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            
            # HTML with Auto-Play Audio
            sound_code = f"""
                <html>
                <body style="margin:0; overflow:hidden;">
                    <audio autoplay="true" style="display:none;">
                        <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
                    </audio>
                    <script>
                        // Optional: Clean up memory after playing
                        document.querySelector("audio").onended = function() {{
                            this.remove();
                        }};
                    </script>
                </body>
                </html>
            """
            # Create the iframe, but CSS will throw it off-screen
            components.html(sound_code, height=0, width=0)
            
    except Exception as e:
        st.error(f"Audio Error: {e}")

def render_custom_status(text, bg_color, icon):
    """Renders a status box with specific pixel height."""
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
            height: 60px; /* PIXEL LOCK */
            overflow: hidden;
        ">
            <span style="font-size: 24px; margin-right: 10px;">{icon}</span>
            {text}
        </div>
    """, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout=LAYOUT)
    inject_css()

    # --- SIDEBAR (Cached) ---
    with st.sidebar:
        # Load Logo from RAM (Instant)
        logo_img = load_image_from_disk(LOGO_FILE)
        if logo_img:
            st.image(logo_img, use_container_width=True)
        else:
            st.warning(f"⚠️ Upload '{LOGO_FILE}'")

        # Load GIF from RAM (Instant)
        # Note: Animated GIFs in PIL can be tricky, so we use URL fallback if needed
        # But st.image handles file paths well.
        if os.path.exists(GIF_FILE):
             st.image(GIF_FILE, caption="MediaPipe Tracking")
        else:
             st.image(GIF_URL, caption="MediaPipe Tracking")

        st.title("How to use")
        st.markdown("""
        1. **Enable Camera**.
        2. Show gesture.
        3. Listen to the voice.
        
        **Gestures:** ✋ Hello, ✌️ Peace, ✊ No, 🤘 Rock, 👌 OK
        """)
        st.divider()
        st.markdown("Dev: **Arshbir Singh**")

    # --- MAIN PAGE ---
    st.title(f"{PAGE_ICON} {PAGE_TITLE}")
    st.markdown("### Translating Silence into Sound")

    col1, col2 = st.columns([1, 1])

    # --- INPUT SECTION ---
    with col1:
        st.subheader("1. Input")
        tab_cam, tab_up = st.tabs(["📷 Camera", "📂 Upload"])
        
        input_buffer = None
        with tab_cam:
            input_buffer = st.camera_input("Capture")
        with tab_up:
            upl = st.file_uploader("Upload", type=["jpg", "png"])
            if upl: input_buffer = upl

    # --- OUTPUT SECTION ---
    with col2:
        st.subheader("2. Analysis")
        result_container = st.container()

    # --- LOGIC ---
    if input_buffer:
        try:
            # Load & Resize (Prevent Size Jumps)
            img = Image.open(input_buffer).convert("RGB")
            img = ImageOps.fit(img, (640, 480), method=Image.Resampling.LANCZOS)
            frame = np.array(img)

            # AI
            gesture, annotated_img = classify_gesture(frame)

            # Render
            with result_container:
                st.image(annotated_img, caption="Vision View", use_container_width=True)

                if gesture is None:
                    render_custom_status("No hand detected.", "#f8d7da", "⚠️")
                elif gesture == "UNKNOWN":
                    render_custom_status("Unknown gesture.", "#fff3cd", "❓")
                else:
                    render_custom_status(f"Detected: {gesture}", "#d4edda", "✅")
                    
                    # Audio Trigger
                    if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture:
                        audio_file = speak(gesture)
                        st.session_state.last_spoken = gesture
                        play_audio_iframe(audio_file)

        except Exception as e:
            with result_container:
                st.error(f"Error: {e}")
    else:
        with result_container:
            st.info("Waiting for input...")

if __name__ == "__main__":
    main()