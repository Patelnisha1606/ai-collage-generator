import os
import glob
import time
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename

import config
from analysis.image_analyzer import ImageAnalyzer
from analysis.collection_analyzer import CollectionAnalyzer
from selection.photo_ranker import PhotoRanker
from selection.photo_selector import PhotoSelector
from layouts.template_selector import TemplateSelector
from collage.collage_builder import CollageBuilder
from collage.renderer import Renderer

api_bp = Blueprint('api', __name__)

analyzer = ImageAnalyzer()
collection_analyzer = CollectionAnalyzer()
ranker = PhotoRanker()
selector = PhotoSelector()
template_selector = TemplateSelector()
builder = CollageBuilder()

def clear_directory(directory):
    for f in glob.glob(os.path.join(directory, "*")):
        try:
            os.remove(f)
        except:
            pass

@api_bp.route("/api/upload", methods=["POST"])
def upload():
    if "images" not in request.files:
        return jsonify({"error": "No images provided"}), 400
        
    files = request.files.getlist("images")
    if not files or files[0].filename == '':
        return jsonify({"error": "No selected files"}), 400

    clear_directory(config.UPLOAD_FOLDER)
    clear_directory(config.OUTPUT_FOLDER)

    saved_files = []
    for f in files:
        if f and f.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            filename = secure_filename(f.filename)
            filepath = os.path.join(config.UPLOAD_FOLDER, filename)
            f.save(filepath)
            saved_files.append(filepath)

    if not saved_files:
        return jsonify({"error": "No valid images uploaded"}), 400

    # 1. Photo Understanding
    results = []
    for img_path in saved_files:
        result = analyzer.analyze(img_path)
        result["score"] = ranker.score(result)
        results.append(result)

    # 2. Collection Understanding
    collection_theme = collection_analyzer.analyze(results)

    # 3. Choose Best Photos
    selected = selector.select_best(results, count=6)
    
    # 4. Template Intelligence
    layout, layout_style = template_selector.choose(len(selected), collection_theme)
    
    if len(selected) > len(layout):
        selected = selected[:len(layout)]

    # 5. Smart Placement
    canvas, placement_details = builder.build(selected, layout)
    
    output_filename = f"collage_{int(time.time())}.jpg"
    output_path = os.path.join(config.OUTPUT_FOLDER, output_filename)
    
    Renderer.save(canvas, output_path)

    return jsonify({
        "message": "Collage Generated",
        "output_url": f"/outputs/{output_filename}",
        "collection_theme": collection_theme,
        "layout_style": layout_style,
        "selected_count": len(selected),
        "analysis": [
            {
                "filename": os.path.basename(p["image"]),
                "event": p["event"],
                "mood": p["mood"],
                "scene": p["scene"],
                "colors": p["colors"],
                "score": float(round(p["score"], 2))
            } for p in selected
        ],
        "placements": [
            {
                "filename": os.path.basename(p["image"]),
                "slot_size": p["slot_size"],
                "reason": p["reason"]
            } for p in placement_details
        ]
    })

@api_bp.route("/outputs/<filename>")
def serve_output(filename):
    return send_file(os.path.join(config.OUTPUT_FOLDER, filename))
