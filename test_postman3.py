from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

with open('test_img.jpg', 'rb') as f:
    files = {'image': ('test_img.jpg', f, 'image/jpeg')}
    try:
        response = client.post("/create-collage", files=files)
        print("Status:", response.status_code)
        print("Response:", response.text)
    except Exception as e:
        import traceback
        traceback.print_exc()
