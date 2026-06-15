import asyncio
import uuid
import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI()

@app.post("/test-upload")
async def test_upload(request: Request):
    content_type = request.headers.get("content-type", "")
    print("Content-Type:", content_type)
    
    form = await request.form()
    print("Form keys:", form.keys())
    
    file_fields = form.getlist("image")
    print("file_fields:", file_fields)
    
    results = []
    for upload in file_fields:
        info = {
            "type": str(type(upload)),
            "dir": dir(upload),
            "filename": getattr(upload, 'filename', 'unknown'),
            "has_read": hasattr(upload, 'read'),
            "has_file": hasattr(upload, 'file')
        }
        
        if hasattr(upload, 'read'):
            content = await upload.read()
            info["content_len_from_await_read"] = len(content)
        
        if hasattr(upload, 'file'):
            # try to seek to 0 and read sync
            upload.file.seek(0)
            content_sync = upload.file.read()
            info["content_len_from_file_read"] = len(content_sync)
            
        results.append(info)
        
    return JSONResponse(results)

if __name__ == "__main__":
    uvicorn.run(app, port=5001)
