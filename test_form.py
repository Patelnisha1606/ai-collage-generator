import asyncio
from fastapi import FastAPI, Request, UploadFile
from fastapi.testclient import TestClient

app = FastAPI()

@app.post("/test")
async def test_form(request: Request):
    form = await request.form()
    file_fields = form.getlist("image")
    print("file_fields:", file_fields)
    results = []
    for upload in file_fields:
        has_read = hasattr(upload, 'read')
        is_uploadfile = isinstance(upload, UploadFile)
        print("has_read:", has_read, "is_uploadfile:", is_uploadfile)
        if isinstance(upload, UploadFile):
            content = await upload.read()
            results.append({"filename": upload.filename, "size": len(content)})
    return results

client = TestClient(app)

def run():
    # Test file upload
    files = {'image': ('test.txt', b'hello world', 'text/plain')}
    response = client.post("/test", files=files)
    print("Response:", response.json())

if __name__ == "__main__":
    run()
