from ultralytics import YOLO
import cv2

class ThreatDetector:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)

        
        self.threat_objects = [
            "backpack",
            "handbag",
            "suitcase",
            "knife",
            "scissors",
        ]

    def detect(self, frame):
        results = self.model(frame, verbose=False)
        detections = []

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls.item())
                label = self.model.names[cls_id]
                confidence = float(box.conf.item())
                bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]

                if label in self.threat_objects:
                    detections.append({
                        "label": label,
                        "confidence": confidence,
                        "bbox": bbox,
                        "is_threat": True
                    })

        return detectifrom ultralytics import YOLO
import cv2

class ThreatDetector:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)

        # Objects we consider threats
        self.threat_objects = [
            "backpack",
            "handbag",
            "suitcase",
            "knife",
            "scissors",
        ]

    def detect(self, frame):
        results = self.model(frame, verbose=False)
        detections = []

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls.item())
                label = self.model.names[cls_id]
                confidence = float(box.conf.item())
                bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]

                if label in self.threat_objects:
                    detections.append({
                        "label": label,
                        "confidence": confidence,
                        "bbox": bbox,
                        "is_threat": True
                    })

        return detections
ons
