import json

log_path = r"C:\Users\Admin\.gemini\antigravity\brain\578928fa-ffe8-4153-9794-b5a83394768d\.system_generated\tasks\task-594.log"
with open(log_path, "r", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
