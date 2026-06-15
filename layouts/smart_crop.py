from PIL import Image

class SmartCrop:
    def crop(self, image_path, target_w, target_h, face_boxes=None):
        img = Image.open(image_path)
        img_w, img_h = img.size
        
        target_aspect = target_w / target_h
        img_aspect = img_w / img_h
        
        if img_aspect > target_aspect:
            # Image is wider than needed -> crop width
            new_w = int(img_h * target_aspect)
            new_h = img_h
        else:
            # Image is taller than needed -> crop height
            new_w = img_w
            new_h = int(img_w / target_aspect)
            
        # Determine center point
        if face_boxes and len(face_boxes) > 0:
            cx_rel = sum(f["xmin"] + f["width"]/2 for f in face_boxes) / len(face_boxes)
            cy_rel = sum(f["ymin"] + f["height"]/2 for f in face_boxes) / len(face_boxes)
            
            cx = int(cx_rel * img_w)
            cy = int(cy_rel * img_h)
        else:
            cx = img_w // 2
            cy = img_h // 2
            
        # Calculate bounding box
        left = cx - new_w // 2
        top = cy - new_h // 2
        right = cx + new_w // 2
        bottom = cy + new_h // 2
        
        # Clamp to image boundaries
        if left < 0:
            right -= left
            left = 0
        if top < 0:
            bottom -= top
            top = 0
        if right > img_w:
            left -= (right - img_w)
            right = img_w
        if bottom > img_h:
            top -= (bottom - img_h)
            bottom = img_h
            
        # Crop and finally resize to target size
        cropped = img.crop((max(0, left), max(0, top), min(img_w, right), min(img_h, bottom)))
        return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)