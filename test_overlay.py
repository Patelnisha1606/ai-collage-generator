import requests
import json
from PIL import Image

# Create 2 dummy images
img1 = Image.new("RGB", (600, 800), "red")
img1.save("uploads/test1.jpg")
img2 = Image.new("RGB", (600, 800), "blue")
img2.save("uploads/test2.jpg")

payload = {
    "selected_photos": [
        {"image": "c:/Users/Admin/ai_collage_generator/uploads/test1.jpg"},
        {"image": "c:/Users/Admin/ai_collage_generator/uploads/test2.jpg"}
    ],
    "layout_slots": [
        [100, 200, 450, 800],
        [650, 200, 450, 800]
    ],
    "overlay": "layouts/overlays/birthday.png"
}

res = requests.post("http://127.0.0.1:5000/generate", json=payload)
print(res.json())
