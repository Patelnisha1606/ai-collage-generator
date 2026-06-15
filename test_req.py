import requests
import json

try:
    with open("uploads/testimg.jpg", "rb") as f:
        res = requests.post("http://127.0.0.1:5000/analyze", files={"images": f})
        print(res.status_code)
        print(res.text)
except Exception as e:
    print(e)
