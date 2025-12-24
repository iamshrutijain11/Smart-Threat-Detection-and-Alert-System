from sort import Sort
import numpy as np

class ObjectTracker:
    def __init__(self):
        self.tracker = Sort(max_age=30, min_hits=3, iou_threshold=0.3)
        self.tracked_objects = {}
    
    def update(self, detections):
        """Track objects across frames"""
        if len(detections) == 0:
            return []
        
        # Convert detections to numpy array [x1, y1, x2, y2, score]
        dets = np.array([
            [*d['bbox'], d['confidence']] 
            for d in detections
        ])
        
        # Update tracker
        tracked = self.tracker.update(dets)
        
        return tracked
    
    def check_stationary(self, track_id, position, threshold_time=30):
        """Check if object is stationary (unattended)"""
        # Logic to detect unattended objects
        pass