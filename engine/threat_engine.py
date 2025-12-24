import cv2
import time
import os
import logging
import numpy as np
from ultralytics import YOLO
from engine.gesture_engine import GestureEngine

logger = logging.getLogger(__name__)

class ThreatEngine:
    def __init__(self, model_path: str | None = None):
        # Prefer explicit model_path, then try local model files to avoid large automatic downloads
        candidates = [model_path] if model_path else []
        candidates += ["models/yolov8m.pt", "models/yolov8n.pt"]
        chosen = None
        for p in candidates:
            if p and os.path.exists(p):
                chosen = p
                break
        chosen = chosen or (model_path or "models/yolov8n.pt")
        if chosen != (model_path or "models/yolov8n.pt"):
            logger.info(f"Using local model {chosen}")
        
        self.model = YOLO(chosen)
        self.gesture_engine = GestureEngine()
        
        self.mode = "threat"  # threat | gesture
        self.running = False
        
        # Advanced threat detection configuration
        self.CONF = 0.45
        self.IOU = 0.5
        self.IMG_SIZE = 640
        self.PROXIMITY_THRESHOLD = 150
        
        # Time thresholds for unattended bags
        self.LOW_TIME = 10
        self.MED_TIME = 25
        self.HIGH_TIME = 45
        
        # Object classifications
        self.BAG_CLASSES = ["backpack", "handbag", "suitcase"]
        self.WEAPON_CLASSES = ["knife", "scissors"]
        
        # Colors for visualization (BGR)
        self.COLORS = {
            "person": (0, 165, 255),
            "bag": (255, 0, 255),
            "weapon": (0, 0, 255),
            "benign": (0, 255, 0),
            "attended": (0, 255, 0),
            "medium": (0, 255, 255),
            "high": (0, 0, 255)
        }
        
        # State management
        self.object_state = {}
        self.frame_id = 0
        
        # Camera setup
        self.cap = None
        self.camera_source = "Webcam"
        self.mobile_ip = os.environ.get("MOBILE_CAMERA_IP", "http://192.168.1.45:8080")
        self._setup_camera()
        
        # Create directories for saving frames
        self._setup_directories()
    
    def _setup_directories(self):
        """Create directories for saving detected objects"""
        self.SNAPSHOT_DIR = "saved_frames"
        self.WEAPON_DIR = os.path.join(self.SNAPSHOT_DIR, "weapons")
        self.BAG_DIR = os.path.join(self.SNAPSHOT_DIR, "bags")
        self.NORMAL_DIR = os.path.join(self.SNAPSHOT_DIR, "normal_objects")
        self.PERSON_DIR = os.path.join(self.SNAPSHOT_DIR, "persons")
        
        for directory in [self.WEAPON_DIR, self.BAG_DIR, self.NORMAL_DIR, self.PERSON_DIR]:
            os.makedirs(directory, exist_ok=True)
    
    def _setup_camera(self):
        """Setup camera connection (mobile or webcam)"""
        if self.mobile_ip and self.mobile_ip.strip():
            print(f"[INFO] Trying mobile camera at {self.mobile_ip}")
            self.cap = cv2.VideoCapture(self.mobile_ip + "/video", cv2.CAP_FFMPEG)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            time.sleep(1)
            
            ret, test_frame = self.cap.read()
            if ret and test_frame is not None:
                self.camera_source = "Mobile"
                print("[OK] Mobile camera connected")
                return True
            else:
                print("[WARN] Mobile camera failed, switching to webcam")
                if self.cap:
                    self.cap.release()
                self.cap = None
        
        # Fallback to webcam
        self.cap = cv2.VideoCapture(0)
        self.camera_source = "Webcam"
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        if self.cap.isOpened():
            print("[OK] Webcam connected")
            return True
        else:
            print("[ERROR] No camera available")
            return False

    def switch_mode(self):
        self.mode = "gesture" if self.mode == "threat" else "threat"
        return self.mode

    def get_live_frame(self):
        """Get a live frame from camera"""
        if not self.cap or not self.cap.isOpened():
            return None, {"error": "Camera not available"}
        
        ret, frame = self.cap.read()
        if not ret or frame is None:
            # Try to reconnect mobile camera
            if self.camera_source == "Mobile" and self.mobile_ip:
                self.cap.release()
                time.sleep(0.5)
                self.cap = cv2.VideoCapture(self.mobile_ip + "/video", cv2.CAP_FFMPEG)
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                ret, frame = self.cap.read()
                if not ret:
                    return None, {"error": "Frame capture failed"}
            else:
                return None, {"error": "Frame capture failed"}
        
        if frame.size == 0:
            return None, {"error": "Empty frame"}
        
        frame = cv2.resize(frame, (640, 480))
        
        if self.running:
            return self.process_frame(frame)
        else:
            return frame, {"mode": self.mode, "status": "idle"}

    def process_frame(self, frame):
        """Process frame with advanced threat detection"""
        if self.mode == "gesture":
            return self.gesture_engine.process(frame)
        
        self.frame_id += 1
        now = time.time()
        
        # Run YOLO detection
        results = self.model(
            frame,
            conf=self.CONF,
            iou=self.IOU,
            imgsz=self.IMG_SIZE,
            verbose=False
        )
        
        persons = []
        objects = []
        threat_level = "SAFE"
        
        if results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            
            # Generate simple IDs for tracking
            for i, (box, cls) in enumerate(zip(boxes, clss)):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                name = self.model.names[cls]
                
                # Simple ID based on position and class
                tid = hash((int(cx/50), int(cy/50), name)) % 10000
                
                if tid not in self.object_state:
                    self.object_state[tid] = {"last_seen": now, "alerted": False, "saved": False}
                
                objects.append((tid, name, (x1, y1, x2, y2), (cx, cy)))
                
                if name == "person":
                    persons.append((cx, cy))
        
        # Process detections and draw annotations
        detections = []
        for tid, name, box, center in objects:
            x1, y1, x2, y2 = box
            cx, cy = center
            
            detection_data = {
                "id": tid,
                "class": name,
                "box": [x1, y1, x2, y2],
                "center": [cx, cy]
            }
            
            if name == "person":
                cv2.rectangle(frame, (x1, y1), (x2, y2), self.COLORS["person"], 2)
                cv2.putText(frame, "Person", (x1, y1-6),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLORS["person"], 2)
                
                # Save person image
                if not self.object_state[tid]["saved"]:
                    cv2.imwrite(f"{self.PERSON_DIR}/person_{tid}.jpg", frame)
                    self.object_state[tid]["saved"] = True
                
                detection_data["type"] = "person"
                
            elif name in self.WEAPON_CLASSES:
                cv2.rectangle(frame, (x1, y1), (x2, y2), self.COLORS["weapon"], 3)
                cv2.putText(frame, f"WEAPON: {name.upper()}", (x1, y1-8),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.COLORS["weapon"], 2)
                threat_level = "CRITICAL"
                
                if not self.object_state[tid]["alerted"]:
                    cv2.imwrite(f"{self.WEAPON_DIR}/WEAPON_{name}_{tid}.jpg", frame)
                    self.object_state[tid]["alerted"] = True
                
                detection_data["type"] = "weapon"
                detection_data["threat_level"] = "CRITICAL"
                
            elif name in self.BAG_CLASSES:
                attended = False
                for px, py in persons:
                    if np.hypot(cx-px, cy-py) < self.PROXIMITY_THRESHOLD:
                        self.object_state[tid]["last_seen"] = now
                        attended = True
                        break
                
                t = now - self.object_state[tid]["last_seen"]
                
                if attended:
                    color = self.COLORS["attended"]
                    label = f"{name} | ATTENDED"
                    bag_status = "attended"
                elif t > self.HIGH_TIME:
                    color = self.COLORS["high"]
                    label = f"{name} | UNATTENDED {int(t)}s"
                    threat_level = "HIGH"
                    bag_status = "unattended_high"
                elif t > self.MED_TIME:
                    color = self.COLORS["medium"]
                    label = f"{name} | SUSPICIOUS {int(t)}s"
                    if threat_level == "SAFE":
                        threat_level = "MEDIUM"
                    bag_status = "unattended_medium"
                else:
                    color = self.COLORS["bag"]
                    label = f"{name}"
                    bag_status = "normal"
                
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                cv2.putText(frame, label, (x1, y1-8),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                if not self.object_state[tid]["saved"]:
                    cv2.imwrite(f"{self.BAG_DIR}/{name}_{tid}.jpg", frame)
                    self.object_state[tid]["saved"] = True
                
                detection_data["type"] = "bag"
                detection_data["status"] = bag_status
                detection_data["unattended_time"] = int(t)
                
            else:
                # Normal objects
                cv2.rectangle(frame, (x1, y1), (x2, y2), self.COLORS["benign"], 2)
                cv2.putText(frame, name, (x1, y1-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLORS["benign"], 2)
                
                if not self.object_state[tid]["saved"]:
                    cv2.imwrite(f"{self.NORMAL_DIR}/{name}_{tid}.jpg", frame)
                    self.object_state[tid]["saved"] = True
                
                detection_data["type"] = "object"
            
            detections.append(detection_data)
        
        # Add status overlay
        cv2.putText(frame, f"THREAT: {threat_level}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                   (0, 0, 255) if threat_level != "SAFE" else (0, 255, 0), 2)
        cv2.putText(frame, f"Source: {self.camera_source}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        metadata = {
            "mode": "threat",
            "threat_level": threat_level,
            "detections": detections,
            "total_objects": len(objects),
            "persons": len(persons),
            "camera_source": self.camera_source
        }
        
        return frame, metadata

    def infer_image(self, image, conf: float = 0.45, iou: float = 0.5, imgsz: int = 640):
        """Run a single-image inference and return detections and an annotated image."""
        results = self.model(
            image,
            conf=conf,
            iou=iou,
            imgsz=imgsz,
            verbose=False
        )

        detections = []
        if results and results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            confs = results[0].boxes.conf.cpu().numpy()
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            for box, score, cls in zip(boxes, confs, clss):
                x1, y1, x2, y2 = map(int, box)
                class_name = self.model.names[int(cls)]
                
                detection = {
                    "class": class_name,
                    "confidence": float(score),
                    "box": [x1, y1, x2, y2],
                    "type": self._classify_object_type(class_name)
                }
                detections.append(detection)

        # Use results[0].plot() which draws boxes on a copy of the image when available
        try:
            annotated = results[0].plot()
        except Exception:
            annotated = image

        return detections, annotated
    
    def _classify_object_type(self, class_name: str) -> str:
        """Classify object type for threat analysis"""
        if class_name == "person":
            return "person"
        elif class_name in self.WEAPON_CLASSES:
            return "weapon"
        elif class_name in self.BAG_CLASSES:
            return "bag"
        else:
            return "object"

    def reload_model(self, model_path: str):
        """Reload the model from a given path (hot-reload)."""
        if not model_path or not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        self.model = YOLO(model_path)
        return {"model": model_path}

    def get_model_info(self):
        try:
            model_path = getattr(self.model, "path", None) or getattr(self.model, "model", None) or None
        except Exception:
            model_path = None
        return {"model_path": model_path, "names": self.model.names}
    
    def start(self):
        """Start the threat detection engine"""
        self.running = True
        logger.info("Threat detection engine started")
    
    def stop(self):
        """Stop the threat detection engine"""
        self.running = False
        logger.info("Threat detection engine stopped")
    
    def get_status(self):
        """Get comprehensive status"""
        return {
            "running": self.running,
            "mode": self.mode,
            "camera_source": self.camera_source,
            "mobile_ip": self.mobile_ip,
            "model_loaded": self.model is not None,
            "total_tracked_objects": len(self.object_state),
            "camera_available": self.cap is not None and self.cap.isOpened()
        }
    
    def release(self):
        """Release resources"""
        if self.cap:
            self.cap.release()
        self.running = False