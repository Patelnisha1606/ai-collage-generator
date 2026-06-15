import torch
import open_clip 
from PIL import Image

class SceneDetector:
    def __init__(self, model=None, preprocess=None):
        if model is None or preprocess is None:
            self.model, _, self.preprocess = open_clip.create_model_and_transforms(
                "ViT-B-32",
                pretrained="laion2b_s34b_b79k"
            )
        else:
            self.model = model
            self.preprocess = preprocess
            
        self.categories = {
            "events": [
                "Vintage", "Monsoon", "Summer Vibe", "Love Stories", "Paper Craft", 
                "Wedding", "Wander Memories", "Little Joys", "Wallpaper", "Urban Day", 
                "Nature Vibe", "Mom & Me", "Family Memories", "Save the Date", "Recap", 
                "Minimal Chic", "Graduation", "flower", "Campus Day", "Friend", 
                "Film", "Dad Moment", "Child Day", "Birthday", "Anniversary"
            ],
            "scenes": ["beach", "indoor", "outdoor", "sunset", "nature", "city", "restaurant"],
            "moods": ["happy", "romantic", "energetic", "calm", "nostalgic", "fun"],
            "colors": ["vibrant colors", "dark and moody", "bright and airy", "black and white", "pastel colors"],
            "styles": ["candid", "portrait", "landscape", "action shot", "food photography"]
        }

    def detect(self, image_path):
        image = self.preprocess(Image.open(image_path)).unsqueeze(0)
        
        results = {}
        
        # Template prompts for better zero-shot accuracy
        templates = {
            "events": "a photo with a {} theme",
            "scenes": "a photo of a {} scene",
            "moods": "a photo conveying a {} mood",
            "colors": "a photo with {} palette",
            "styles": "a {} style photo"
        }
        
        with torch.no_grad():
            image_features = self.model.encode_image(image)
            image_features /= image_features.norm(dim=-1, keepdim=True)
            
            for category, labels in self.categories.items():
                template = templates.get(category, "a photo of a {}")
                text_prompts = [template.format(label) for label in labels]
                
                text = open_clip.tokenize(text_prompts)
                text_features = self.model.encode_text(text)
                text_features /= text_features.norm(dim=-1, keepdim=True)
                
                # Temperature scaled dot product is standard for CLIP
                # We can also just do softmax on the direct dot product
                probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)
                scores = probs[0].tolist()
                
                # Get the highest scoring label for this category
                best_idx = scores.index(max(scores))
                results[category] = {
                    "best": labels[best_idx],
                    "score": round(scores[best_idx], 2)
                }

        return results