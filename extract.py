import re
with open(r'C:\Users\Admin\.gemini\antigravity\brain\1b8292d7-263c-41dd-ac34-a1be8e08158d\.system_generated\steps\1344\content.md', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract potential keys or json parts
matches = re.findall(r'\"parts\":\[\"(.*?)\"\]', content)

with open(r'C:\Users\Admin\ai_collage_generator\extracted_text.txt', 'w', encoding='utf-8') as out:
    for i, m in enumerate(matches):
        out.write(f"Message {i}:\n{m}\n\n")

    out.write("--- Other matches ---\n")
    # Also find 'sk-' anywhere just in case
    sk_matches = re.findall(r'sk-[a-zA-Z0-9_-]+', content)
    for m in sk_matches:
        out.write(f"{m}\n")
        
    out.write("--- Generic API key patterns ---\n")
    # Also find any string that has 'api' and 'key' close together
    api_key_contexts = re.findall(r'.{0,50}api.{0,10}key.{0,50}', content, re.IGNORECASE)
    for m in api_key_contexts:
        out.write(f"{m}\n")
