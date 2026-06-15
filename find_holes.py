import cv2
import numpy as np
from PIL import Image

def find_transparent_holes(image_path):
    img = Image.open(image_path).convert("RGBA")
    data = np.array(img)
    
    # Create a binary mask where alpha == 0 is 255 (white), else 0 (black)
    alpha = data[:, :, 3]
    mask = np.where(alpha == 0, 255, 0).astype(np.uint8)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    holes = []
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        # Filter out very small artifacts
        if w > 50 and h > 50:
            holes.append((x, y, w, h))
            
    print(f"Holes for {image_path}: {holes}")

if __name__ == "__main__":
    find_transparent_holes("uploads/image (2).png")
    find_transparent_holes("uploads/image (3).png")
