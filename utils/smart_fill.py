import os
import uuid
import random
from PIL import Image, ImageDraw, ImageFont

import config

def generate(empty_slots_count: int, theme: dict) -> list[str]:
    """
    Generate decorative 'Smart Fill' images to fill empty slots.
    Returns a list of temporary file paths.
    """
    if empty_slots_count <= 0:
        return []

    # Get theme color or default
    theme_colors = theme.get('colors', ["#2e2e2e", "#8c7ae6", "#e1b12c", "#44bd32", "#0097e6"])
    theme_name = theme.get('theme', 'general').capitalize()
    
    quotes = [
        f"{theme_name} Memories",
        "Beautiful Day",
        "Timeless Moments",
        "Together Forever",
        "Cherished Time",
        "A Picture Speaks a Thousand Words",
        "Capturing Life",
        "Unforgettable"
    ]

    generated_paths = []
    os.makedirs(config.OUTPUT_FOLDER, exist_ok=True)

    for i in range(empty_slots_count):
        # Create a solid color image
        bg_color = random.choice(theme_colors)
        img = Image.new('RGB', (800, 800), color=bg_color)
        draw = ImageDraw.Draw(img)
        
        text = random.choice(quotes)
        
        # We don't have a specific TTF font guaranteed, so we use default font
        # but scale it up by drawing multiple times or just using a basic loaded font if available.
        # To make it safe on any OS without downloading fonts, we'll try to load a basic font.
        try:
            # Try a default windows font or fallback to default
            font = ImageFont.truetype("arial.ttf", 60)
        except Exception:
            font = ImageFont.load_default()

        # Calculate text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        x = (800 - text_w) / 2
        y = (800 - text_h) / 2
        
        # Determine contrast color
        text_color = "#ffffff" if bg_color not in ["#ffffff", "#f0f0f0", "white"] else "#000000"
        
        draw.text((x, y), text, font=font, fill=text_color)
        
        # Add a decorative border
        draw.rectangle([20, 20, 780, 780], outline=text_color, width=4)
        
        filename = f"smart_fill_{uuid.uuid4().hex[:8]}.jpg"
        filepath = os.path.join(config.OUTPUT_FOLDER, filename)
        img.save(filepath, "JPEG", quality=90)
        generated_paths.append(filepath)

    return generated_paths
