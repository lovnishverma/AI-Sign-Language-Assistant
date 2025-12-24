def match_gesture(finger_states, gesture_rules):
    """
    Matches finger state with stored gestures
    """
    for name, info in gesture_rules.items():
        if finger_states == info["pattern"]:
            return name
    return None
