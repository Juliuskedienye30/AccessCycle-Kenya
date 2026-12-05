"""Validation for accessibility / interaction preferences. These describe HOW INUA should work, never a diagnosis."""
TOGGLES = ["audio_enabled", "speech_to_text", "text_to_speech", "captions", "simple_language", "large_text", "high_contrast",
           "keyboard_navigation", "reduce_typing", "reduce_scrolling", "step_by_step", "sign_language_mode", "image_description", "onboarded"]
CHOICES = {"language": {"en", "sw"}, "input_mode": {"typing", "speaking", "mixed"}, "output_mode": {"text", "audio", "both"},
           "voice_preference": {"default", "slower", "faster"}}


def clean_prefs(data):
    """Returns (clean_dict, error_message_or_None). Unknown keys are ignored."""
    clean = {}
    for key, value in data.items():
        if key in TOGGLES:
            if not isinstance(value, bool):
                return None, f"{key} must be true or false"
            clean[key] = value
        elif key in CHOICES:
            if value not in CHOICES[key]:
                return None, f"{key} must be one of: {', '.join(sorted(CHOICES[key]))}"
            clean[key] = value
    return clean, None
