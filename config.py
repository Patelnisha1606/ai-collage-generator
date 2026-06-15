import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Core config
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")
TEMPLATE_FOLDER = os.path.join(BASE_DIR, "assets/templates")

# External API Configuration
EXTERNAL_API_KEY = "Bearer IWGkI4GkjRt6fScJL1oBCCe7MYINeUGAjRiDnVMZmujUOtUbVx"
TEMPLATES_API_URL = "https://arkayaicollagemaker.mobilehubs.website/api/get_frame_by_category_id"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(TEMPLATE_FOLDER, exist_ok=True)

CANVAS_WIDTH = 1200
CANVAS_HEIGHT = 1200
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max upload

# External API Configuration
# Replace this URL with your actual API endpoint.
# Example: "https://api.mywebsite.com/get-templates"
EXTERNAL_TEMPLATE_API = None