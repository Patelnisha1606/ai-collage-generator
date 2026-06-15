import os
import time
import uuid
import json
import shutil
import requests as http_requests
from io import BytesIO
from typing import List
from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image as PILImage
PILImage.MAX_IMAGE_PIXELS = None
import config
from preprocessing.processor import ImageProcessor
from analysis.image_analyzer import ImageAnalyzer
from analysis.collection_analyzer import CollectionAnalyzer
from layouts.template_selector import TemplateSelector
from selection.photo_selector import PhotoSelector
from collage.collage_builder import CollageBuilder
from collage.renderer import Renderer
from utils.analytics import tracker
from utils import smart_fill

app = FastAPI(title="AI Collage Generator API")

# Mount folders for static serving
os.makedirs(config.OUTPUT_FOLDER, exist_ok=True)
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.TEMPLATE_FOLDER, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=config.OUTPUT_FOLDER), name="outputs")
app.mount("/templates_static", StaticFiles(directory=config.TEMPLATE_FOLDER), name="templates_static")
app.mount("/uploads_static", StaticFiles(directory=config.UPLOAD_FOLDER), name="uploads_static")

# Initialize modules
processor = ImageProcessor()
analyzer = ImageAnalyzer()
collection_analyzer = CollectionAnalyzer()
template_selector = TemplateSelector()
photo_selector = PhotoSelector()
builder = CollageBuilder()

def save_image_bytes(content: bytes, session_dir: str, original_name: str = "") -> str:
    """Validate image bytes with PIL and save to disk. Returns filepath or empty string."""
    safe_name_str = str(original_name).encode('ascii', 'replace').decode('ascii')
    if not content or len(content) < 100:
        print(f"  -> Skipping empty/tiny data ({len(content) if content else 0} bytes) from: {safe_name_str}")
        return ""
    
    try:
        img = PILImage.open(BytesIO(content))
        img.load()
        fmt = img.format or "JPEG"
        print(f"  -> Valid image: {safe_name_str} | format={fmt} | size={img.size} | {len(content)} bytes")
    except Exception as e:
        safe_e = str(e).encode('ascii', 'replace').decode('ascii')
        print(f"  -> Invalid image data from {safe_name_str}: {safe_e}")
        return ""
    
    ext_map = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "GIF": ".gif", "BMP": ".bmp"}
    ext = ext_map.get(fmt, ".jpg")
    safe_name = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(session_dir, safe_name)
    
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Preprocess (orientation fix, resize, RGB conversion)
    processor.preprocess(filepath)
    return filepath

def download_image_url(url: str, session_dir: str) -> str:
    """Download an image from a URL and save it. Returns filepath or empty string."""
    try:
        print(f"  -> Downloading: {url[:80]}...")
        res = http_requests.get(url, stream=True, timeout=15)
        if res.status_code != 200:
            print(f"  -> HTTP {res.status_code} for {url}")
            return ""
        content = res.content
        return save_image_bytes(content, session_dir, url.split("/")[-1][:30])
    except Exception as e:
        print(f"  -> Download failed for {url}: {e}")
        return ""


@app.get("/")
async def serve_frontend():
    return FileResponse("templates/index.html")

@app.post("/upload")
async def upload_image(image: UploadFile = File(...)):
    """Simple API to just upload an image and get its URL back."""
    session_id = uuid.uuid4().hex
    session_dir = os.path.join(config.UPLOAD_FOLDER, session_id)
    os.makedirs(session_dir, exist_ok=True)
    
    content = await image.read()
    filepath = save_image_bytes(content, session_dir, image.filename)
    
    if not filepath:
        raise HTTPException(status_code=400, detail="Invalid image file")
        
    relative_path = os.path.relpath(filepath, config.UPLOAD_FOLDER).replace("\\", "/")
    url = f"/uploads_static/{relative_path}"
    
    return {
        "status": "success",
        "message": "Image uploaded successfully",
        "url": url,
        "filename": image.filename
    }

@app.post("/api/v1/create-collage")
async def create_collage(request: Request):
    """
    Smart endpoint that auto-detects the input format:
    
    METHOD 1 - form-data with files:
        Key: image  |  Type: File  |  Value: select your photo(s)
    
    METHOD 2 - raw JSON body:
        { "image_urls": ["https://example.com/photo1.jpg", "https://example.com/photo2.jpg"] }
    """
    start_time = time.time()
    content_type = request.headers.get("content-type", "")
    
    session_id = uuid.uuid4().hex
    session_dir = os.path.join(config.UPLOAD_FOLDER, session_id)
    os.makedirs(session_dir, exist_ok=True)
    
    saved_files = []
    
    # ============================================
    # AUTO-DETECT: form-data vs JSON
    # ============================================
    if "multipart/form-data" in content_type:
        print(f"\n=== FORM-DATA UPLOAD (session: {session_id}) ===")
        form = await request.form()
        
        # Get all files from the form (supports key "image" or "images")
        file_fields = form.getlist("image") or form.getlist("images") or form.getlist("file") or form.getlist("files")
        
        if not file_fields:
            # Try to get ANY file from the form
            for key, value in form.multi_items():
                if hasattr(value, 'read'):
                    file_fields.append(value)
        
        print(f"  Found {len(file_fields)} file field(s) in form")
        
        for upload in file_fields:
            if hasattr(upload, 'read'):
                content = await upload.read()
                name = getattr(upload, 'filename', 'unknown')
                fp = save_image_bytes(content, session_dir, name)
                if fp:
                    saved_files.append(fp)
            elif isinstance(upload, str) and upload.startswith("http"):
                # User pasted a URL as text in form-data
                fp = download_image_url(upload, session_dir)
                if fp:
                    saved_files.append(fp)
    
    elif "application/json" in content_type:
        print(f"\n=== JSON URL UPLOAD (session: {session_id}) ===")
        try:
            body = await request.json()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON body")
        
        urls = body.get("image_urls") or body.get("urls") or body.get("images") or []
        if isinstance(urls, str):
            urls = [urls]
        
        for url in urls:
            fp = download_image_url(url.strip(), session_dir)
            if fp:
                saved_files.append(fp)
    
    else:
        # Try to read as JSON anyway
        print(f"\n=== UNKNOWN CONTENT TYPE: {content_type} (session: {session_id}) ===")
        try:
            body = await request.json()
            urls = body.get("image_urls") or body.get("urls") or body.get("images") or []
            if isinstance(urls, str):
                urls = [urls]
            for url in urls:
                fp = download_image_url(url.strip(), session_dir)
                if fp:
                    saved_files.append(fp)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Could not parse your request. Use either: "
                       "(1) form-data with key 'image' and Type=File, "
                       "or (2) raw JSON body: {\"image_urls\": [\"https://...\"]}"
            )
    
    # ============================================
    # VALIDATE WE HAVE IMAGES
    # ============================================
    if not saved_files:
        raise HTTPException(
            status_code=400,
            detail="No valid images received! Please make sure you: "
                   "(1) In Postman Body > form-data, set Key='image', Type=File, "
                   "then click 'Select files' to pick an actual photo. "
                   "OR (2) Use raw JSON: {\"image_urls\": [\"https://your-image-url.jpg\"]}"
        )
    
    print(f"  Successfully saved {len(saved_files)} image(s)")
    tracker.track_upload(len(saved_files))

    # --- 2. AI Analysis ---
    analysis_results = []
    for img_path in saved_files:
        try:
            res = analyzer.analyze(img_path)
            analysis_results.append(res)
        except Exception as e:
            print(f"  Skipping corrupted image {img_path}: {e}")

    if not analysis_results:
        raise HTTPException(status_code=400, detail="No photos passed AI quality analysis.")

    # --- 3. Theme Detection ---
    theme = collection_analyzer.analyze(analysis_results)
    tracker.track_analysis()
    print(f"  AI Theme: {theme.get('theme', '?')}")

    # --- 4. Best Photo Selection ---
    selected_photos = photo_selector.select_best(analysis_results, count=len(saved_files))
    print(f"Selected {len(selected_photos)} photos out of {len(saved_files)} saved files.")

    # --- 4.5 Grouping Logic (Semantic Super-Categories) ---
    SUPER_CATEGORIES = {
        "Love & Wedding": ["Wedding", "Love Stories", "Anniversary", "Save the Date"],
        "Friends & Travel": ["Wander Memories", "Friend", "Urban Day", "Nature Vibe", "Summer Vibe", "Monsoon", "beach", "sunset", "outdoor"],
        "Family": ["Mom & Me", "Family Memories", "Dad Moment", "Child Day"],
        "Milestones": ["Graduation", "Birthday", "Campus Day"],
        "Aesthetics": ["Vintage", "Paper Craft", "Wallpaper", "Minimal Chic", "flower", "Film", "Little Joys"]
    }
    
    def get_super_category(event_name):
        for super_cat, events in SUPER_CATEGORIES.items():
            if event_name in events:
                return super_cat
        return "Aesthetics" # Fallback
        
    from collections import defaultdict
    super_groups = defaultdict(list)
    granular_counts = defaultdict(lambda: defaultdict(int))
    
    for photo in selected_photos:
        photo_theme = photo.get("events", {}).get("best", theme.get("theme", "general"))
        super_cat = get_super_category(photo_theme)
        super_groups[super_cat].append(photo)
        granular_counts[super_cat][photo_theme] += 1
        
    # Determine representative granular theme for each super category group
    valid_groups = {}
    for super_cat, photos in super_groups.items():
        if len(photos) >= 2:
            majority_theme = max(granular_counts[super_cat], key=granular_counts[super_cat].get)
            valid_groups[majority_theme] = photos
            
    # Fallback if all groups were filtered out (e.g. user uploaded only 1 image total)
    if not valid_groups:
        valid_groups = {theme.get("theme", "general"): selected_photos}

    output_urls = []
    user_image_web_urls = []
    total_slots = 0
    total_required_count = 0
    global_template_idx = 0
    generated_templates_info = []
    
    first_overlay_filename = "none.png"
    first_style_name = "Unknown"

    # --- 5. Template Selection & Build per Group ---
    for group_theme, group_photos in valid_groups.items():
        print(f"\nProcessing Group: {group_theme} ({len(group_photos)} photos)")
        
        # Create a specific theme dict for this group
        group_theme_dict = theme.copy()
        group_theme_dict["theme"] = group_theme
        
        templates = template_selector.choose(len(group_photos), group_theme_dict)
        if not templates:
            print(f"  Warning: No templates found for {group_theme}")
            continue
            
        tracker.track_template()
        
        if first_overlay_filename == "none.png" and templates[0][2]:
            first_overlay_filename = os.path.basename(templates[0][2])
            first_style_name = templates[0][1]

        remaining_group_photos = group_photos.copy()
        
        # Process each template in this group separately
        for layout, style_name, overlay, image_input_count in templates:
            global_template_idx += 1
            print(f"  Template {global_template_idx}: {style_name} | Slots: {len(layout)} | input_count: {image_input_count}")
            if not overlay:
                continue
                
            required_count = int(image_input_count) if image_input_count else len(layout)
            total_slots += len(layout)
            total_required_count += required_count
            
            # Take images for this template
            user_images_for_template = remaining_group_photos[:required_count]
            remaining_group_photos = remaining_group_photos[required_count:]
            
            # Fill remaining slots with initial user images if we don't have enough to fill all physical slots
            if len(user_images_for_template) < len(layout):
                empty_count = len(layout) - len(user_images_for_template)
                if len(group_photos) > 0:
                    print(f"  Reusing {empty_count} initial images for template {global_template_idx}...")
                    for i in range(empty_count):
                        photo_to_reuse = group_photos[i % len(group_photos)]
                        user_images_for_template.append(photo_to_reuse)
                else:
                    print(f"  Generating {empty_count} Smart Fill items for template {global_template_idx}...")
                    fill_paths = smart_fill.generate(empty_count, group_theme_dict)
                    for fp in fill_paths:
                        user_images_for_template.append({
                            "image": fp,
                            "score": 1.0,
                            "faces": [],
                            "blur": 0,
                            "brightness": 128
                        })

            for photo_dict in user_images_for_template:
                fp = photo_dict["image"]
                rel = os.path.relpath(fp, config.UPLOAD_FOLDER).replace("\\", "/")
                user_image_web_urls.append(f"/uploads_static/{rel}")
                
            # --- 7. Build the final collage for this template ---
            canvas, placements = builder.build(user_images_for_template, layout, overlay=overlay)

            output_filename = f"collage_{uuid.uuid4().hex}.jpg"
            output_path = os.path.join(config.OUTPUT_FOLDER, output_filename)
            Renderer.save(canvas, output_path)
            
            output_url = f"/outputs/{output_filename}"
            output_urls.append(output_url)
            
            template_filename = os.path.basename(overlay)
            generated_templates_info.append({
                "category": group_theme,
                "style_name": style_name,
                "template_url": f"/templates_static/{template_filename}",
                "output_url": output_url
            })


    # --- 8. Session data for Web Editor ---
    overlay_filename = first_overlay_filename
    web_template_url = f"/templates_static/{overlay_filename}"
    
    multi_output_url = f"/view-multiple/{session_id}"

    session_data = {
        "status": "success",
        "template_url": web_template_url,
        "theme": theme,
        "style_name": first_style_name,
        "image_input_count": total_required_count,
        "needed_slots": total_slots,
        "user_images": user_image_web_urls,
        "output_urls": output_urls,
        "output_url": multi_output_url,
        "generated_collages": generated_templates_info
    }

    session_file = os.path.join(session_dir, "data.json")
    with open(session_file, "w") as f:
        json.dump(session_data, f)

    gen_time_ms = (time.time() - start_time) * 1000
    tracker.track_generation(gen_time_ms)
    print(f"  DONE in {round(gen_time_ms)}ms\n")
    
    base_url = str(request.base_url).rstrip("/")
    return JSONResponse({
        "status": "success",
        "message": "Collage built! Open editor_url to preview/download, or use output_url directly.",
        "editor_url": f"{base_url}/editor/{session_id}",
        "output_url": f"{base_url}{multi_output_url}",
        "generation_time_ms": round(gen_time_ms, 2),
        "ai_analysis": {
            "collection_theme": theme,
            "photos_analyzed": len(analysis_results),
            "template_style": templates[0][1] if templates else "Unknown",
            "image_input_count_required": total_required_count,
            "total_slots": total_slots
        }
    })

@app.get("/view-multiple/{session_id}")
def serve_multiple_views(session_id: str):
    session_file = os.path.join(config.UPLOAD_FOLDER, session_id, "data.json")
    if not os.path.exists(session_file):
        return HTMLResponse("Session not found", status_code=404)
        
    with open(session_file, "r") as f:
        data = json.load(f)
        
    output_urls = data.get("output_urls", [data.get("output_url", "")])
    
    images_html = ""
    for idx, url in enumerate(output_urls):
        filename = os.path.basename(url)
        images_html += f"""
        <div class="collage-item">
            <div class="image-container">
                <img src="{url}" alt="Final AI Collage {idx+1}">
            </div>
            <div class="download-container">
                <a href="{url}" download="{filename}" class="btn-download">⬇ Download Collage {idx+1}</a>
            </div>
        </div>
        """
        
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>AI Collage Final Images</title>
        <style>
            body {{ margin: 0; padding: 40px 0; background-color: #0e0e0e; display: flex; flex-direction: column; align-items: center; min-height: 100vh; font-family: sans-serif; gap: 60px; }}
            .collage-item {{ display: flex; flex-direction: column; align-items: center; width: 100%; }}
            .image-container {{ position: relative; max-width: 90vw; display: flex; justify-content: center; }}
            img {{ max-width: 100%; object-fit: contain; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border-radius: 8px; }}
            .download-container {{ margin-top: 20px; }}
            .btn-download {{ background: #4d96ff; color: #fff; padding: 12px 24px; font-size: 16px; font-weight: bold; text-decoration: none; border-radius: 30px; border: none; cursor: pointer; display: inline-block; transition: background 0.2s; }}
            .btn-download:hover {{ background: #3b7ce0; }}
        </style>
    </head>
    <body>
        {images_html}
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/view/{filename}")
def serve_final_view(filename: str):
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>AI Collage Final Image</title>
        <style>
            body {{ margin: 0; padding: 0; background-color: #0e0e0e; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; font-family: sans-serif; }}
            .image-container {{ position: relative; max-width: 90vw; max-height: 85vh; display: flex; justify-content: center; }}
            img {{ max-width: 100%; max-height: 85vh; object-fit: contain; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border-radius: 8px; }}
            .download-container {{ margin-top: 20px; }}
            .btn-download {{ background: #4d96ff; color: #fff; padding: 12px 24px; font-size: 16px; font-weight: bold; text-decoration: none; border-radius: 30px; border: none; cursor: pointer; display: inline-block; transition: background 0.2s; }}
            .btn-download:hover {{ background: #3b7ce0; }}
        </style>
    </head>
    <body>
        <div class="image-container">
            <img src="/outputs/{filename}" alt="Final AI Collage">
        </div>
        <div class="download-container">
            <a href="/outputs/{filename}" download="{filename}" class="btn-download">⬇ Download Collage</a>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/editor/{session_id}")
def serve_editor(session_id: str):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return FileResponse(os.path.join(base_dir, "templates", "editor.html"))


@app.get("/api/v1/session/{session_id}")
def get_session_data(session_id: str):
    session_file = os.path.join(config.UPLOAD_FOLDER, session_id, "data.json")
    if not os.path.exists(session_file):
        return JSONResponse({"status": "error", "message": "Session not found"}, status_code=404)
    with open(session_file, "r") as f:
        data = json.load(f)
    return JSONResponse(data)


@app.get("/api/v1/analytics")
def get_analytics():
    return JSONResponse(tracker.get_metrics())
