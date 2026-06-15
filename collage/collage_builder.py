from PIL import Image
from layouts.smart_crop import SmartCrop

class CollageBuilder:
    def __init__(self):
        self.cropper = SmartCrop()

    def build(self, photos, layout, overlay=None):
        canvas_width, canvas_height = 1200, 1200
        overlay_img = None
        
        # If there's an overlay, adopt its exact size instead of 1200x1200
        if overlay:
            try:
                overlay_img = Image.open(overlay).convert("RGBA")
                canvas_width, canvas_height = overlay_img.size
            except Exception as e:
                print(f"Error loading overlay: {e}")
                
        canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
        
        # Sort layout slots by area (width * height) descending
        sorted_slots = sorted(layout, key=lambda s: s[2] * s[3], reverse=True)
        
        placement_details = []
        
        for photo, slot in zip(photos, sorted_slots):
            x, y, w, h = slot
            
            img = self.cropper.crop(
                image_path=photo["image"], 
                target_w=w, 
                target_h=h, 
                face_boxes=photo.get("face_boxes")
            )
            
            canvas.paste(img, (x, y))
            
            placement_details.append({
                "image": photo["image"],
                "slot_size": f"{w}x{h}",
                "reason": "Highest score" if w*h == max([s[2]*s[3] for s in layout]) else "Standard placement"
            })
            
        if overlay_img:
            try:
                canvas.paste(overlay_img, (0, 0), overlay_img)
            except Exception as e:
                print(f"Error applying overlay: {e}")
            
        return canvas, placement_details