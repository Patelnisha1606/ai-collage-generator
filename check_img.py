from PIL import Image
import glob
import os

images = glob.glob("outputs/*.jpg")
latest = max(images, key=os.path.getctime)
img = Image.open(latest)
print("Size:", img.size)
print("Color at 0,0:", img.getpixel((0,0)))
print("Color at 1100,1100:", img.getpixel((1100,1100)))
