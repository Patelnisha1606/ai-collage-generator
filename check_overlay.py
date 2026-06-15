from PIL import Image
import glob
import os

images = glob.glob("c:/Users/Admin/ai_collage_generator/outputs/*.jpg")
latest = max(images, key=os.path.getctime)
img = Image.open(latest)

print("Size:", img.size)
print("Color at 0,0 (should be pink from overlay):", img.getpixel((0,0)))
print("Color at 325,600 (center of left hole, should be red):", img.getpixel((325,600)))
