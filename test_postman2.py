from fastapi.testclient import TestClient
from main import app
import traceback

client = TestClient(app)

files = {'image': ('test_img.jpg', b'fake image content for testing', 'image/jpeg')}
try:
    response = client.post("/create-collage", files=files)
    print("Status:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    traceback.print_exc()
