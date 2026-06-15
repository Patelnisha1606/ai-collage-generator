import sys
sys.path.append('.')
from layouts.template_selector import TemplateSelector

ts = TemplateSelector()
cat = ts.fetch_categories_from_api()
for c in cat:
    if c['name'] == 'Recap':
        frames = c.get('frames', [])
        res = ts.allocate_templates(frames, 10)
        print("Recap frames counts:", [f.get('image_input_count') for f in frames])
        print("Allocated:", [f.get('image_input_count') for f in res])
