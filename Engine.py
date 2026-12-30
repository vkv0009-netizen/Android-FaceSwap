"""Face-swap engine integration point.

InsightFace and ONNX Runtime are not currently supplied by standard
python-for-android recipes. This module therefore reports that limitation
cleanly instead of crashing during application startup.
"""

from pathlib import Path


class FaceSwapEngine:
    def __init__(self):
        self.app = None
        self.swapper = None
        self.initialization_error = None
        try:
            import cv2  # noqa: F401
            import numpy  # noqa: F401
            from insightface.app import FaceAnalysis  # noqa: F401
            from insightface.model_zoo import get_model  # noqa: F401
        except Exception as exc:
            self.initialization_error = str(exc)

    def load_model(self, model_path):
        path = Path(model_path)
        if not path.is_file():
            return False, "The selected ONNX model file does not exist."
        if self.initialization_error:
            return False, (
                "AI dependencies are unavailable in this Android build. "
                "InsightFace and ONNX Runtime need Android-compatible native "
                f"integration. Details: {self.initialization_error}"
            )
        try:
            from insightface.app import FaceAnalysis
            from insightface.model_zoo import get_model
            self.app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
            self.app.prepare(ctx_id=-1, det_size=(640, 640))
            self.swapper = get_model(str(path), providers=["CPUExecutionProvider"])
            return True, "Model loaded."
        except Exception as exc:
            return False, f"Model loading failed: {exc}"

    def process(self, model_path, source_path, target_path):
        if not Path(source_path).is_file() or not Path(target_path).is_file():
            return False, "Source or target file could not be found."
        loaded, message = self.load_model(model_path)
        if not loaded:
            return False, message
        return False, (
            "The AI runtime loaded, but image/video processing and Android "
            "media export still need to be implemented and tested."
        )
