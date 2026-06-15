class CollectionAnalyzer:

    def analyze(self, analyzed_images):

        if not analyzed_images:
            return {
                "theme": "general",
                "secondary": "mixed",
                "style": "classic",
                "avg_faces": 0,
                "portrait_count": 0,
                "landscape_count": 0,
                "portrait_ratio": 0.5,
                "orientation": "portrait"
            }

        event_counts = {}
        mood_counts = {}
        scene_counts = {}
        
        portrait_count = 0
        landscape_count = 0
        total_faces = 0

        for img in analyzed_images:
            # New OpenCLIP format extraction
            best_event = img.get("events", {}).get("best")
            if best_event:
                event_counts[best_event] = event_counts.get(best_event, 0) + 1
                
            best_mood = img.get("moods", {}).get("best")
            if best_mood:
                mood_counts[best_mood] = mood_counts.get(best_mood, 0) + 1
                
            best_scene = img.get("scenes", {}).get("best")
            if best_scene:
                scene_counts[best_scene] = scene_counts.get(best_scene, 0) + 1

            # Face count
            total_faces += img.get("face_count", 0)

            # Orientation analysis
            width = img.get("width", 0)
            height = img.get("height", 0)

            if height >= width:
                portrait_count += 1
            else:
                landscape_count += 1

        # --------------------
        # Theme Detection
        # --------------------
        theme = "general"
        if event_counts:
            theme = max(event_counts, key=event_counts.get)

        secondary = "mixed"
        if scene_counts:
            secondary = max(scene_counts, key=scene_counts.get)

        style = "classic"
        if mood_counts:
            style = max(mood_counts, key=mood_counts.get)
            
        # Map some common CLIP styles to our template styles for better matching
        if style == "vibrant colors":
            style = "vibrant"
        elif style == "happy":
            style = "warm"
        elif style == "nostalgic":
            style = "classic"
        elif style == "romantic":
            style = "hero"
        elif style == "calm":
            style = "neutral"

        # --------------------
        # Face Stats
        # --------------------
        avg_faces = total_faces / len(analyzed_images) if analyzed_images else 0

        # --------------------
        # Orientation Stats
        # --------------------
        total_photos = portrait_count + landscape_count
        portrait_ratio = portrait_count / total_photos if total_photos > 0 else 0.5
        orientation = "portrait" if portrait_ratio >= 0.5 else "landscape"

        return {
            "theme": theme,
            "secondary": secondary,
            "style": style,

            "avg_faces": round(
                avg_faces,
                2
            ),

            "portrait_count": portrait_count,
            "landscape_count": landscape_count,

            "portrait_ratio": round(
                portrait_ratio,
                2
            ),

            "orientation": orientation
        }