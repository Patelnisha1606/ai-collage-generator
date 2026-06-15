import requests

url = "http://localhost:5001/test-upload"
with open('test_img.jpg', 'rb') as f:
    files = {'image': ('test_img.jpg', f, 'image/jpeg')}
    try:
        response = requests.post(url, files=files)
        print("Status:", response.status_code)
        print("Response:", response.text)
    except Exception as e:
        print("Error:", e)
