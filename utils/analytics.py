import time

class Analytics:
    def __init__(self):
        self.metrics = {
            "photos_uploaded": 0,
            "analysis_complete": 0,
            "template_selected_ai": 0,
            "collage_generated": 0,
            "download_success": 0,
            "share_success": 0,
            "generation_time_avg_ms": 0.0,
            "_total_gen_time": 0.0
        }
        
    def track_upload(self, count):
        self.metrics["photos_uploaded"] += count
        
    def track_analysis(self):
        self.metrics["analysis_complete"] += 1
        
    def track_template(self):
        self.metrics["template_selected_ai"] += 1
        
    def track_generation(self, time_ms):
        self.metrics["collage_generated"] += 1
        self.metrics["_total_gen_time"] += time_ms
        self.metrics["generation_time_avg_ms"] = self.metrics["_total_gen_time"] / self.metrics["collage_generated"]
        
    def get_metrics(self):
        return self.metrics

# Global singleton
tracker = Analytics()
