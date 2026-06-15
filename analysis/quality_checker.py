import cv2
import numpy as np

class QualityChecker:
    @staticmethod
    def analyze_quality(image_path):
        image = cv2.imread(image_path)
        if image is None:
            return {"quality": 0.0, "blur": 0, "brightness": 0}

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Blur/Sharpness via Laplacian variance
        blur = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Brightness
        brightness = np.mean(gray)
        
        # Quality composite score (0 to 1)
        # Normalize blur (assume 500+ is perfectly sharp)
        norm_blur = min(blur / 500.0, 1.0)
        
        # Normalize brightness (penalty if too dark or too bright)
        if brightness < 40 or brightness > 230:
            norm_bright = 0.5
        else:
            norm_bright = 1.0
            
        quality = round((norm_blur * 0.7) + (norm_bright * 0.3), 2)
        
        return {
            "quality": float(quality),
            "blur": float(blur),
            "brightness": float(brightness)
        }