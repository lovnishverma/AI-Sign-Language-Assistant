"""
Hand2Voice: AI-Powered Sign Language Assistant
----------------------------------------------
Version: 8.0.0 (Skeleton Loading & Audio Fix)
Author: Arshbir Singh

Changelog:
- Implemented "Skeleton Layout": The result area reserves 480px height even when empty.
- Replaced Audio Iframe with Direct HTML Audio (No hidden frames to shake layout).
- Cached all assets to prevent sidebar flicker.
"""

import streamlit as st
import numpy as np
from PIL import Image, ImageOps
import os
import base64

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
        /* A. FORCE SCROLLBAR (Stops Left/Right Jumps) */
        html { overflow-y: scroll; }

        /* B. LOCK MAIN IMAGE HEIGHT (The Critical Fix) */
        /* This forces the "Vision View" to be 400px tall ALWAYS, even if empty */
        div[data-testid="stImage"] {
            min-height: 400px;
            display: flex;
            align-items: center;
            justify-content: center;
            background-color: #f0f2f6; /* Light gray placeholder color */
            border-radius: 10px;
        }

        /* C. LOCK SIDEBAR IMAGE HEIGHT */
        [data-testid="stSidebar"] [data-testid="stImage"] {
            min-height: 100px;
            transition: none;
        }

        /* D. CLEANUP ALERTS */
        .stAlert { transition: none !important; }
        .block-container { padding-top: 2rem; }
        
        /* E. HIDE AUDIO ELEMENT COMPLETELY */
        audio { display: none; }
    </style>
"""

# --- 2. CACHING (Performance) ---
@st.cache_data
def load_image(path):
    """Loads image once, keeps in memory."""
    if os.path.exists(path):
        return Image.open(path)
    return None

def inject_css():
    st.markdown(STABILIZATION_CSS, unsafe_allow_html=True)

# --- 3. DIRECT HTML AUDIO (No Iframe Shaking) ---
def play_audio_html(file_path):
    """
    Plays audio using a simple hidden HTML tag. 
    Because it's just a text tag, it has NO layout footprint.
    """
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            
            # Simple HTML Audio - Lightweight & Invisible
            # We add a random ID to ensure the browser sees it as a "new" sound
            sound_code = f"""
                <audio autoplay="true" style="display:none;">
                    <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
                </audio>
            """
            st.markdown(sound_code, unsafe_allow_html=True)
            
    except Exception as e:
        st.error(f"Audio Error: {e}")

def render_custom_status(text, bg_color, icon):
    """Renders a status box with FIXED pixel height."""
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
            height: 60px; /* LOCK HEIGHT */
            overflow: hidden;
        ">
            <span style="font-size: 24px; margin-right: 10px;">{icon}</span>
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
        
        # Determine Animation Source
        if os.path.exists(GIF_FILE):
            st.image(GIF_FILE, caption="MediaPipe Tracking")
        else:
            st.image(GIF_URL, caption="MediaPipe Tracking")

        st.title("How to use")
        st.markdown("""
        1. **Enable Camera**.
        2. Show gesture.
        3. Listen to voice.
        """)
        st.divider()
        st.markdown("Dev: **Arshbir Singh**")

    # --- MAIN UI ---
    st.title(f"{PAGE_ICON} {PAGE_TITLE}")
    st.markdown("### Translating Silence into Sound")

    col1, col2 = st.columns([1, 1])

    # --- INPUT ---
    with col1:
        st.subheader("1. Input")
        tab_cam, tab_up = st.tabs(["📷 Camera", "📂 Upload"])
        
        input_buffer = None
        with tab_cam:
            input_buffer = st.camera_input("Capture")
        with tab_up:
            upl = st.file_uploader("Upload", type=["jpg", "png"])
            if upl: input_buffer = upl

    # --- OUTPUT ---
    with col2:
        st.subheader("2. Analysis")
        result_container = st.container()

    # --- PROCESSING ---
    if input_buffer:
        try:
            # Load & Resize
            img = Image.open(input_buffer).convert("RGB")
            img = ImageOps.fit(img, (640, 480), method=Image.Resampling.LANCZOS)
            frame = np.array(img)

            gesture, annotated_img = classify_gesture(frame)

            with result_container:
                # This image now has a CSS min-height of 400px enforced
                st.image(annotated_img, caption="Vision View", use_container_width=True)

                if gesture is None:
                    render_custom_status("No hand detected.", "#f8d7da", "⚠️")
                elif gesture == "UNKNOWN":
                    render_custom_status("Unknown gesture.", "#fff3cd", "❓")
                else:
                    render_custom_status(f"Detected: {gesture}", "#d4edda", "✅")
                    
                    if "last_spoken" not in st.session_state or st.session_state.last_spoken != gesture:
                        audio_file = speak(gesture)
                        st.session_state.last_spoken = gesture
                        play_audio_html(audio_file)

        except Exception as e:
            st.error(f"Error: {e}")
            
    else:
        # --- EMPTY STATE (THE FIX) ---
        # When waiting, we render a BLANK image of the same size.
        # This prevents the page from collapsing to 0px and then jumping to 400px.
        with result_container:
            # Create a gray placeholder image (640x480)
            placeholder = Image.new('RGB', (640, 480), (240, 242, 246))
            st.image(placeholder, caption="Waiting for input...", use_container_width=True)

if __name__ == "__main__":
    main()