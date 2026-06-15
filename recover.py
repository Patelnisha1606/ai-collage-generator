import json

with open("extracted.txt", "r", encoding="utf-8") as f:
    line = f.read().strip()

# It's a JSON line
try:
    data = json.loads(line)
    # The original CodeContent
    content = data["tool_calls"][0]["args"]["CodeContent"]
    import os
    os.makedirs("templates", exist_ok=True)
    with open("templates/index.html", "w", encoding="utf-8") as out:
        out.write(content)
    print("Recovered original index.html")
except Exception as e:
    print(f"Error: {e}")
