from analysis.face_detector import FaceDetector
from analysis.quality_checker import QualityChecker
from analysis.scene_detector import SceneDetector
import cv2

class ImageAnalyzer:
    def __init__(self):
        # Initialize SceneDetector (which loads OpenCLIP)
        self.scene_detector = SceneDetector()
        # Pass the loaded model to FaceDetector to avoid loading it twice
        self.face_detector = FaceDetector(
            model=self.scene_detector.model,
            preprocess=self.scene_detector.preprocess
        )

    def analyze(self, image_path):
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")

        height, width = image.shape[:2]

        # -------------------------
        # AI Understanding
        # -------------------------
        face_info = self.face_detector.detect(image_path)
        quality_info = QualityChecker.analyze_quality(image_path)
        clip_labels = self.scene_detector.detect(image_path)

        # -------------------------
        # Final Analysis Object
        # -------------------------
        return {
            "image": image_path,
            "width": width,
            "height": height,

            # Face Analysis
            "face_count": face_info.get("faces", 0),
            "smiles": face_info.get("smiles", 0),
            "face_boxes": face_info.get("locations", []),
            "max_face_size": face_info.get("max_face_size", 0),
            "people": face_info.get("people", []),

            # Quality
            "quality": quality_info.get("quality", 0),
            "blur": quality_info.get("blur", 0),
            "brightness": quality_info.get("brightness", 0),

            # Semantic Analysis
            "events": clip_labels.get("events", {}),
            "scenes": clip_labels.get("scenes", {}),
            "moods": clip_labels.get("moods", {}),
            "colors": clip_labels.get("colors", {}),
            "styles": clip_labels.get("styles", {})
        }