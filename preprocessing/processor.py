import os
from PIL import Image, ExifTags

class ImageProcessor:
    def __init__(self, target_size=(1600, 1600)):
        self.target_size = target_size

    def preprocess(self, image_path):
        """
        Normalizes orientation, resizes to a manageable max dimension,
        and ensures RGB format. Overwrites the file directly to save memory.
        """
        try:
            img = Image.open(image_path)
            
            # Normalize orientation from EXIF
            try:
                for orientation in ExifTags.TAGS.keys():
                    if ExifTags.TAGS[orientation] == 'Orientation':
                        break
                exif = img._getexif()
                if exif is not None and orientation in exif:
                    if exif[orientation] == 3:
                        img = img.rotate(180, expand=True)
                    elif exif[orientation] == 6:
                        img = img.rotate(270, expand=True)
                    elif exif[orientation] == 8:
                        img = img.rotate(90, expand=True)
            except (AttributeError, KeyError, IndexError):
                pass
            
            # Ensure RGB
            if img.mode != "RGB":
                img = img.convert("RGB")
                
            # Auto-trim blank white sections
            from PIL import ImageChops
            bg = Image.new(img.mode, img.size, img.getpixel((0,0)))
            diff = ImageChops.difference(img, bg)
            diff = ImageChops.add(diff, diff, 2.0, -100)
            bbox = diff.getbbox()
            if bbox:
                img = img.crop(bbox)
                
            # Resize
            img.thumbnail(self.target_size, Image.Resampling.LANCZOS)
            
            # Compress & Save
            img.save(image_path, "JPEG", quality=85)
            return True
        except Exception as e:
            print(f"Error preprocessing {image_path}: {e}")
            return False
