"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
Version: 9.0.0 (The Concrete Layout)
Author: Arshbir Singh

Fixes:
- Enforces strict 450px height on ALL main containers to prevent vertical collapse.
- Uses 'object-fit' to ensure images don't resize the container.
- Caches all assets to prevent sidebar reloading.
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

# --- 1. THE CONCRETE CSS (Layout Lock) ---
STABILIZATION_CSS = """
    <style>
        /* A. GLOBAL SCROLLBAR LOCK */
        /* Forces vertical scrollbar track to stay visible, stopping L/R jumps */
        html { overflow-y: scroll; }
        
        /* B. CONTAINER LOCK (The Magic Fix) */
        /* We force the containers holding the images to be EXACTLY 450px tall. */
        /* They cannot shrink when the camera reloads. */
        div[data-testid="stImage"] {
            height: 450px !important;
            width: 100% !important;
            display: flex;
            align-items: center;
            justify-content: center;
            background-color: #f8f9fa;
            border-radius: 10px;
            overflow: hidden; /* Cuts off anything too big */
        }
        
        /* Ensure the image inside fits perfectly without stretching */
        div[data-testid="stImage"] > img {
            height: 100% !important;
            width: auto !important;
            object-fit: contain !important;
        }

        /* C. SIDEBAR LOCK */
        [data-testid="stSidebar"] [data-testid="stImage"] {
            min-height: 100px !important;
            transition: none !important;
        }

        /* D. STOP ANIMATIONS */
        .stAlert { transition: none !important; }
        
        /* E. HIDE AUDIO */
        audio { display: none; }
    </style>
"""

# --- 2. CACHING ASSETS ---
@st.cache_data
def load_image(path):
    if os.path.exists(path):
        return Image.open(path)
    return None

def inject_css():
    st.markdown(STABILIZATION_CSS, unsafe_allow_html=True)

# --- 3. INVISIBLE AUDIO TRIGGER ---
def play_audio_js(file_path):
    """
    Plays audio using pure JavaScript at the bottom of the DOM.
    Zero layout impact.
    """
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            
            # We inject a script that creates an Audio object in memory
            js = f"""
            <script>
                var audio = new Audio("data:audio/mp3;base64,{b64}");
                audio.play();
            </script>
            """
            components.html(js, height=0, width=0)
    except Exception as e:
        print(f"Audio Error: {e}")

def render_status_box(text, color, icon):
    """Renders a fixed-height status box."""
    st.markdown(f"""
        <div style="
            background-color: {color};
            color: #155724;
            padding: 0px 20px;
            height: 60px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            font-weight: bold;
            font-size: 18px;
            border: 1px solid #c3e6cb;
            margin-top: 10px;
        ">
            <span style="font-size: 24px; margin-right: 15px;">{icon}</span>
            {text}
        </div>
    """, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout=LAYOUT)
    inject_css()

    # --- SIDEBAR ---
    with st.sidebar:
        logo = load_image(LOGO_FILE)
        if logo: st.image(logo, use_container_width=True)
        
        # Prefer local GIF
        if os.path.exists(GIF_FILE):
             st.image(GIF_FILE, caption="MediaPipe Tracking")
        else:
             st.image(GIF_URL, caption="MediaPipe Tracking")

        st.title("How to use")
        st.markdown("""
        1. **Enable Camera**.
        2. Show gesture.
        3. Hear translation.
        """)
        st.divider()
        st.markdown("Dev: **Arshbir Singh**")

    # --- MAIN PAGE ---
    st.title(f"{PAGE_ICON} {PAGE_TITLE}")
    st.markdown("### Translating Silence into Sound")

    col1, col2 = st.columns([1, 1])

    # --- INPUT COLUMN ---
    with col1:
        st.subheader("1. Input")
        tab_cam, tab_up = st.tabs(["📷 Camera", "📂 Upload"])
        
        input_buffer = None
        with tab_cam:
            # The Camera widget height varies, but we lock the CONTAINER around it
            input_buffer = st.camera_input("Capture")
        with tab_up:
            upl = st.file_uploader("Upload", type=["jpg", "png"])
            if upl: input_buffer = upl

    # --- OUTPUT COLUMN ---
    with col2:
        st.subheader("2. Analysis")
        # The Result Container
        result_container = st.container()

    # --- PROCESSING LOGIC ---
    if input_buffer:
        try:
            # 1. Image Processing
            img = Image.open(input_buffer).convert("RGB")
            # Force Resize to standard 4:3 Aspect Ratio (640x480)
            img = ImageOps.fit(img, (640, 480), method=Image.Resampling.LANCZOS)
            frame = np.array(img)

            gesture, annotated_img = classify_gesture(frame)

            with result_container:
                # The CSS above forces this image block to be 450px TALL. 
                st.image(annotated_img, caption="Vision View", use_container_width=True)

                if gesture is None:
                    render_status_box("No hand detected", "#f8d7da", "⚠️")
                elif gesture == "UNKNOWN":
                    render_status_box("Unknown gesture", "#fff3cd", "❓")
                else:
                    render_status_box(f"Detected: {gesture}", "#d4edda", "✅")
                    
                    if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture:
                        audio_file = speak(gesture)
                        st.session_state.last_spoken = gesture
                        # Play Audio (Invisible)
                        play_audio_js(audio_file)

        except Exception as e:
            st.error(f"Error: {e}")
    else:
        # --- EMPTY STATE PLACEHOLDER ---
        # This is critical. If no image, we show a grey box of the EXACT SAME SIZE.
        with result_container:
            # Create a blank grey image
            placeholder = Image.new("RGB", (640, 480), (240, 240, 240))
            st.image(placeholder, caption="Waiting...", use_container_width=True)
            # Render an empty status box to hold the space
            render_status_box("Waiting for input...", "#e2e3e5", "⏳")

if __name__ == "__main__":
    main()