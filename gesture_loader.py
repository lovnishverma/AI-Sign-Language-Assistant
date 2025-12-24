import requests

GESTURE_URL = "https://github.com/imarshbir/Hand2Voice/blob/main/gestures/gesture_rules.json"

def load_gestures():
    """
    Loads gesture rules from GitHub
    """
    response = requests.get(GESTURE_URL)
    data = response.json()
    return data["gestures"]
