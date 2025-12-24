import cv2
import numpy as np

def classify_gesture(image: np.ndarray) -> str:
    """
    Lightweight placeholder logic.
    Replace with ML/TFLite later if needed.
    """

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 0)
    _, thresh = cv2.threshold(blur, 120, 255, cv2.THRESH_BINARY)

    white_pixels = np.sum(thresh == 255)
    total_pixels = thresh.size
    ratio = white_pixels / total_pixels

    if ratio > 0.55:
        return "Hello"
    elif 0.35 < ratio <= 0.55:
        return "Yes"
    else:
        return "No"
