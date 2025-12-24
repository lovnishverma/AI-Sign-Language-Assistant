import cv2
import numpy as np
import json

# ---------------- LOAD GESTURE DEFINITIONS ----------------
with open("gesture_rules.json", "r") as f:
    GESTURE_DATA = json.load(f)["gestures"]


def extract_finger_states(image: np.ndarray) -> list:
    """
    Approximate finger open/closed states using vertical intensity analysis.
    Returns a list of 5 values [thumb, index, middle, ring, pinky]
    """

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 0)

    _, binary = cv2.threshold(
        blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    h, w = binary.shape
    zones = np.array_split(binary, 5, axis=1)

    finger_states = []

    for zone in zones:
        white_ratio = np.sum(zone == 255) / zone.size
        finger_states.append(1 if white_ratio > 0.25 else 0)

    return finger_states


def classify_gesture(image: np.ndarray) -> str:
    """
    Match extracted finger states against JSON-defined patterns
    """

    states = extract_finger_states(image)

    for name, info in GESTURE_DATA.items():
        if states == info["pattern"]:
            return name

    return "UNKNOWN"
