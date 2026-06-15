import requests
import config
import os
import glob
import random
import cv2
import numpy as np
from PIL import Image
from collections import deque
import uuid

class TemplateSelector:
    def fetch_categories_from_api(self):
        """Fetch all categories from the specific external API."""
        try:
            api_url = "https://arkayaicollagemaker.mobilehubs.website/api/get_frame_category"
            auth_token = config.EXTERNAL_API_KEY
            if not auth_token.startswith("Bearer "):
                auth_token = f"Bearer {auth_token}"
                
            headers = {
                "Authorization": auth_token,
                "Content-Type": "application/json"
            }
            response = requests.get(api_url, headers=headers)
            
            if response.status_code == 200:
                json_data = response.json()
                if json_data.get("status") is True:
                    return json_data.get("data", [])
            print(f"API Error: {response.status_code} - {response.text}")
            return []
        except Exception as e:
            print(f"Failed to fetch categories from API: {e}")
            return []

    def allocate_templates(self, frames, target_count):
        if not frames:
            return []
            
        valid_frames = []
        for i, f in enumerate(frames):
            c = f.get('image_input_count')
            if c is not None:
                try:
                    valid_frames.append((int(c), i, f))
                except ValueError:
                    pass
                    
        if not valid_frames:
            return [frames[0]]
            
        valid_frames.sort(key=lambda x: x[0], reverse=True)
        
        q = deque()
        q.append((0, []))
        best_combination = None
        visited = set()
        
        def evaluate(comb):
            num_templates = len(comb)
            unique_templates = len(set(i for cap, i, f in comb))
            total_slots = sum(cap for cap, i, f in comb)
            reuse_count = num_templates - unique_templates
            return (reuse_count, num_templates, total_slots)
        
        while q:
            curr_sum, curr_frames = q.popleft()
            
            if curr_sum >= target_count:
                if best_combination is None:
                    best_combination = curr_frames
                else:
                    if evaluate(curr_frames) < evaluate(best_combination):
                        best_combination = curr_frames
                continue
                
            if len(curr_frames) >= 10:
                continue
                
            for cap, i, frame in valid_frames:
                next_sum = curr_sum + cap
                next_frames = list(curr_frames)
                next_frames.append((cap, i, frame))
                state = tuple(sorted([idx for c, idx, f in next_frames]))
                if state not in visited:
                    visited.add(state)
                    q.append((next_sum, next_frames))
                    
        if best_combination:
            return [f for cap, i, f in best_combination]
            
        largest = valid_frames[0]
        num_needed = (target_count + largest[0] - 1) // largest[0]
        return [largest[2]] * max(1, num_needed)

    def get_dynamic_template(self, count, collection_theme):
        event = collection_theme.get("theme", "general").lower()
        api_categories = self.fetch_categories_from_api()
        
        if not api_categories:
            print("No categories returned from API. Aborting.")
            return None
            
        # Hardcoded exact mapping to handle API misspellings and exact names
        EXACT_MAP = {
            "vintage": "Vintage Frame",
            "monsoon": "Monsoon Frame",
            "summer vibe": "Summer Vibe",
            "love stories": "Love Stories",
            "paper craft": "Paper Craft",
            "wedding": "Wedding",
            "wander memories": "Wander Memories",
            "little joys": "Little Joys",
            "wallpaper": "Wallpaper",
            "urban day": "Urban Day",
            "nature vibe": "Nature Vibe",
            "mom & me": "Mom & Me",
            "family memories": "Family Memories",
            "save the date": "Save the Date",
            "recap": "Recap",
            "minimal chic": "Minimal Chic",
            "graduation": "Graduation Frame",
            "flower": "flower",
            "campus day": "Campus Day",
            "friend": "Firend Frame",
            "film": "Film Frame",
            "dad moment": "Dad Moment",
            "child day": "Chil Day",
            "birthday": "Birthday Frame",
            "anniversary": "Anniversary Frame"
        }
        
        matched_category = None
        target_api_name = EXACT_MAP.get(event, event).lower()
        
        # 1. Try exact mapping first
        for category in api_categories:
            if category.get("name", "").lower() == target_api_name:
                matched_category = category
                break
                
        # 2. Fallback to fuzzy match
        if not matched_category:
            event_words = set(event.replace("-", " ").replace("_", " ").split())
            for category in api_categories:
                cat_name = category.get("name", "").lower()
                cat_words = set(cat_name.replace("-", " ").replace("_", " ").split())
                if event in cat_name or cat_name in event:
                    matched_category = category
                    break
                if event_words.intersection(cat_words):
                    matched_category = category
                    break
                
        if not matched_category and len(api_categories) > 0:
            matched_category = api_categories[0]
            
        if not matched_category:
            return None
            
        api_frames = matched_category.get("frames", [])
        if not api_frames:
            print("Matched category has no frames. Aborting.")
            return None
            
        # ALLOCATION LOGIC
        selected_frames = self.allocate_templates(api_frames, count)
        
        templates = []
        
        # Download and process each selected frame independently
        for frame in selected_frames:
            template_url = frame.get("url_full_url")
            print(f"Processing selected frame URL: {template_url}")
            if not template_url:
                print("Skipped: no url_full_url")
                continue
                
            try:
                img_response = requests.get(template_url, stream=True)
                if img_response.status_code != 200:
                    print(f"Skipped: status code {img_response.status_code}")
                    continue
                    
                img = Image.open(img_response.raw).convert("RGBA")
                data = np.array(img)
                alpha = data[:, :, 3]
                mask = np.where(alpha == 0, 255, 0).astype(np.uint8)
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                frame_holes = []
                for c in contours:
                    x, y, w, h = cv2.boundingRect(c)
                    if w > 150 and h > 150:
                        frame_holes.append((x, y, w, h))
                
                input_count = frame.get("image_input_count")
                input_count = int(input_count) if input_count is not None else len(frame_holes)
                
                unique_id = uuid.uuid4().hex[:8]
                temp_overlay_path = os.path.join(config.TEMPLATE_FOLDER, f"temp_api_{matched_category.get('id', 'tmpl')}_{unique_id}.png")
                img.save(temp_overlay_path)
                
                templates.append({
                    "template_id": matched_category.get("name", "API Template"),
                    "category": event,
                    "style": "api_overlay",
                    "slots": len(frame_holes),
                    "image_input_count": input_count,
                    "face_priority": True,
                    "layout": frame_holes,
                    "overlay": temp_overlay_path
                })
                    
            except Exception as e:
                print(f"Error processing frame {template_url}: {e}")
                
        if not templates:
            return None
            
        return templates

    def choose(self, count, collection_theme):
        dynamic_templates = self.get_dynamic_template(count, collection_theme)
        if dynamic_templates:
            results = []
            for dt in dynamic_templates:
                style_name = f"{dt['category'].title()} API Template ({dt['template_id']})"
                results.append((
                    dt["layout"],
                    style_name,
                    dt.get("overlay"),
                    dt.get("image_input_count")
                ))
            return results
        else:
            print("CRITICAL: External API failed and no dynamic template was generated.")
            return [([(0, 0, config.CANVAS_WIDTH, config.CANVAS_HEIGHT)], "API Error Fallback", None, 1)]