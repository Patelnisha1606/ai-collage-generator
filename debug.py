import sys
from layouts.template_selector import TemplateSelector

selector = TemplateSelector()
theme = {
    "theme": "travel",
    "style": "hero",
    "portrait_count": 0,
    "landscape_count": 0,
    "portrait_ratio": 0.5,
    "avg_faces": 0
}

layout, name = selector.choose(1, theme)
print(f"Name: {name}")
print(f"Layout: {layout}")
