import sys
import threading
from pathlib import Path

from PIL import Image
from huggingface_hub import snapshot_download


MODEL_ID = "abacusai/Smaug-AI-Image-Detector"

_detector = None
_model_lock = threading.Lock()


def load_model():
    """Load Smaug model only when first required."""
    global _detector

    if _detector is not None:
        return _detector

    with _model_lock:
        if _detector is not None:
            return _detector

        model_path = snapshot_download(repo_id=MODEL_ID)

        if model_path not in sys.path:
            sys.path.insert(0, model_path)

       from smaug_image_detect import SmaugImageDetect

        _detector = SmaugImageDetect.from_pretrained(model_path)

    return _detector


def detect_image(image_input):
    """
    Detect whether an image is AI-generated or human-created.

    Accepts a PIL Image or an image file path.
    """
    try:
        if isinstance(image_input, Image.Image):
            image = image_input.convert("RGB")
        else:
            with Image.open(image_input) as img:
                image = img.convert("RGB")

        model = load_model()

        ai_probability = float(model(image))
        ai_probability = max(0.0, min(1.0, ai_probability))

        ai_confidence = round(ai_probability * 100, 2)
        human_confidence = round(100 - ai_confidence, 2)

        if ai_probability >= 0.5:
            label = "AI-generated"
            result = "Likely AI-generated"
            confidence = ai_confidence
        else:
            label = "Human-created"
            result = "Likely Human-created"
            confidence = human_confidence

        return {
            "success": True,
            "result": result,
            "label": label,
            "confidence": confidence,
            "all_predictions": [
                {
                    "label": "AI-generated",
                    "confidence": ai_confidence
                },
                {
                    "label": "human",
                    "confidence": human_confidence
                }
            ]
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }