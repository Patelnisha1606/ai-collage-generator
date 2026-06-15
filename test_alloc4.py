import sys
sys.path.append('.')
from layouts.template_selector import TemplateSelector

ts = TemplateSelector()
res = ts.get_dynamic_template(10, {"theme": "Recap"})
print(res)
