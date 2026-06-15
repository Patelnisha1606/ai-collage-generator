import sys
sys.path.append('.')
from layouts.template_selector import TemplateSelector

ts = TemplateSelector()
frames = [{'image_input_count': '1', 'url_full_url': 'a'}, {'image_input_count': '4', 'url_full_url': 'b'}, {'image_input_count': '5', 'url_full_url': 'c'}, {'image_input_count': '4', 'url_full_url': 'd'}, {'image_input_count': '4', 'url_full_url': 'e'}]
res = ts.allocate_templates(frames, 8)
print([f['url_full_url'] for f in res])
