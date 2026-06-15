import requests

url = "http://localhost:5000/create-collage"
files = [('image', ('test_img.jpg', open('test_img.jpg', 'rb'), 'image/jpeg')) for _ in range(10)]

response = requests.post(url, files=files)
print("Status:", response.status_code)
try:
    print(response.json())
except:
    print(response.text)
