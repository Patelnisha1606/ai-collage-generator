import requests
import json

with open("uploads/test.jpg", "wb") as f:
    pass # we don't have a test image, but we can generate one

from PIL import Image
img = Image.new("RGB", (600, 600), "red")
img.save("uploads/test.jpg")

payload = {
    "selected_photos": [{"image": "c:/Users/Admin/ai_collage_generator/uploads/test.jpg"}],
    "layout_slots": [[0, 0, 1200, 1200]]
}

res = requests.post("http://127.0.0.1:5000/generate", json=payload)
print(res.json())
