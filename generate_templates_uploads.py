import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs("uploads", exist_ok=True)

def create_transparent_template(filename, holes, color=(255, 200, 200, 255), text="Happy Birthday!"):
    img = Image.new("RGBA", (1200, 1200), color)
    draw = ImageDraw.Draw(img)
    
    for hole in holes:
        x, y, w, h = hole
        draw.rectangle([x, y, x+w, y+h], fill=(0, 0, 0, 0))
        
    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except:
        font = ImageFont.load_default()
        
    draw.text((600, 50), text, font=font, fill=(255, 255, 255, 255), anchor="mm")
    img.save(filename)

# Birthday Template: 2 slots
holes_birthday = [
    (100, 200, 450, 800),
    (650, 200, 450, 800)
]
create_transparent_template("uploads/birthday.png", holes_birthday, color=(255, 182, 193, 255), text="HAPPY BIRTHDAY")

# Default Template: 1 slot
holes_default = [
    (100, 100, 1000, 1000)
]
create_transparent_template("uploads/default.png", holes_default, color=(173, 216, 230, 255), text="AWESOME MEMORIES")
