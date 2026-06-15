import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs("layouts/overlays", exist_ok=True)

def create_transparent_template(filename, holes, color=(255, 200, 200, 255), text="Happy Birthday!"):
    # Create an RGBA image filled with color (solid)
    img = Image.new("RGBA", (1200, 1200), color)
    draw = ImageDraw.Draw(img)
    
    # "Punch out" the holes by drawing transparent rectangles
    for hole in holes:
        x, y, w, h = hole
        draw.rectangle([x, y, x+w, y+h], fill=(0, 0, 0, 0))
        
    # Draw some text
    # Assuming default font
    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except:
        font = ImageFont.load_default()
        
    draw.text((600, 50), text, font=font, fill=(255, 255, 255, 255), anchor="mm")
    
    img.save(filename)
    print(f"Created {filename}")

# Birthday Template: 2 slots (holes)
# Background: Pink solid with transparent holes
holes_birthday = [
    (100, 200, 450, 800), # Left hole
    (650, 200, 450, 800)  # Right hole
]
create_transparent_template("layouts/overlays/birthday.png", holes_birthday, color=(255, 182, 193, 255), text="HAPPY BIRTHDAY")

# Default Template: 1 big slot
# Background: Blue border
holes_default = [
    (100, 100, 1000, 1000)
]
create_transparent_template("layouts/overlays/default.png", holes_default, color=(173, 216, 230, 255), text="AWESOME MEMORIES")
