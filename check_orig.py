import glob
from PIL import Image

images = glob.glob("c:/Users/Admin/ai_collage_generator/uploads/*")
for img_path in images:
    if "couple-poses" in img_path:
        img = Image.open(img_path)
        print("Found:", img_path)
        print("Size:", img.size)
        print("Color at 0,0:", img.getpixel((0,0)))
        print("Color at 1100,1100:", img.getpixel((img.size[0]-10, img.size[1]-10)))
