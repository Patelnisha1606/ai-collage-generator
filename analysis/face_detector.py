import cv2
import os
import torch
import open_clip
from PIL import Image

class FaceDetector:
    def __init__(self, model=None, preprocess=None):
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_alt2.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        self.model = model
        self.preprocess = preprocess
        self.expressions = ["smiling face", "laughing face", "neutral face", "sad face", "surprised face"]

    def detect(self, image_path):
        image = cv2.imread(image_path)
        if image is None:
            return {"faces": 0, "smiles": 0, "locations": [], "max_face_size": 0, "people": []}
            
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        h, w = image.shape[:2]
        
        faces_detected = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=8,
            minSize=(60, 60)
        )
        
        locations = []
        people_details = []
        max_size = 0.0
        smiles_count = 0
        
        # Load full PIL image for cropping
        pil_image = Image.open(image_path)
        
        for (x, y, fw, fh) in faces_detected:
            # Relative sizing
            r_x, r_y, r_w, r_h = float(x) / w, float(y) / h, float(fw) / w, float(fh) / h
            face_area = r_w * r_h
            if face_area > max_size:
                max_size = face_area
                
            locations.append({
                "xmin": r_x, "ymin": r_y, "width": r_w, "height": r_h
            })
            
            # Crop the face for expression detection
            # Add margin
            margin = int(min(fw, fh) * 0.2)
            crop_x1 = max(0, x - margin)
            crop_y1 = max(0, y - margin)
            crop_x2 = min(w, x + fw + margin)
            crop_y2 = min(h, y + fh + margin)
            
            face_crop = pil_image.crop((crop_x1, crop_y1, crop_x2, crop_y2))
            
            # Detect Expression with CLIP
            expression = "unknown"
            if self.model and self.preprocess:
                processed_face = self.preprocess(face_crop).unsqueeze(0)
                
                # Wrap expressions in templates for better zero-shot accuracy
                text_prompts = [f"a photo of a {expr}" for expr in self.expressions]
                text = open_clip.tokenize(text_prompts)
                
                with torch.no_grad():
                    image_features = self.model.encode_image(processed_face)
                    image_features /= image_features.norm(dim=-1, keepdim=True)
                    
                    text_features = self.model.encode_text(text)
                    text_features /= text_features.norm(dim=-1, keepdim=True)
                    
                    # Apply standard temperature scaling for CLIP dot product
                    probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)
                    scores = probs[0].tolist()
                    
                    best_idx = scores.index(max(scores))
                    expression = self.expressions[best_idx].replace(" face", "")
                    
                    if expression in ["smiling", "laughing"]:
                        smiles_count += 1
                        
            people_details.append({
                "expression": expression,
                "size": round(face_area, 4)
            })

        return {
            "faces": len(faces_detected),
            "smiles": smiles_count,
            "locations": locations,
            "max_face_size": round(max_size, 4),
            "people": people_details
        }