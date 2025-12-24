import cv2
import time
import numpy as np
import os
import asyncio
import base64
from typing import Dict, List, Optional, Tuple
from ultralytics import YOLO
from .hand_gesture_detector import HandGestureDetector

class ThreatDetectorService:
    """
    Advanced threat detection service that integrates with the backend
    Combines YOLO object detection with threat analysis and phone camera support
    """
    
    def __init__(self, model_path: str = "../../models/yolov8n.pt"):
        # Configuration
        self.CONF = 0.45
        self.IOU = 0.5
        self.IMG_SIZE = 640
        self.FRAME_SKIP = 2
        self.PROXIMITY_THRESHOLD = 150
        
        # Time thresholds for unattended bags
        self.LOW_TIME = 10
        self.MED_TIME = 25
        self.HIGH_TIME = 45
        
        # Object classifications
        self.BAG_CLASSES = ["backpack", "handbag", "suitcase"]
        self.WEAPON_CLASSES = ["knife", "scissors"]
        self.OBJECT_CLASSES = ["phone", "laptop", "watch", "wallet", "purse", 
                              "backpack", "handbag", "suitcase", "knife", "scissors"]
        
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
        
        # Initialize models
        self.model = YOLO(model_path)
        self.hand_detector = HandGestureDetector()
        
        # State management
        self.object_state = {}
        self.frame_id = 0
        self.mode = "threat"  # "threat" or "gesture"
        self.running = False
        
        # Camera setup
        self.cap = None
        self.camera_source = "Webcam"
        self.mobile_ip = None
        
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
    
    def setup_camera(self, mobile_ip: Optional[str] = None) -> bool:
        """Setup camera connection (mobile or webcam)"""
        self.mobile_ip = mobile_ip
        
        if mobile_ip and mobile_ip.strip():
            print(f"[INFO] Trying mobile camera at {mobile_ip}")
            self.cap = cv2.VideoCapture(mobile_ip + "/video", cv2.CAP_FFMPEG)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            time.sleep(2)
            
            ret, test_frame = self.cap.read()
            if ret and test_frame is not None:
                self.camera_source = "Mobile"
                print("[OK] Mobile camera connected")
                return True
            else:
                print("[WARN] Mobile camera failed, switching to webcam")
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
    
    def switch_mode(self) -> str:
        """Switch between threat detection and gesture recognition"""
        self.mode = "gesture" if self.mode == "threat" else "threat"
        return self.mode
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Process a single frame and return annotated frame with metadata"""
        self.frame_id += 1
        now = time.time()
        
        if self.mode == "gesture":
            return self._process_gesture_frame(frame)
        else:
            return self._process_threat_frame(frame, now)
    
    def _process_gesture_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Process frame for hand gesture detection"""
        frame, gestures = self.hand_detector.process_frame(frame)
        frame = self.hand_detector.draw_gestures(frame, gestures)
        
        # Add mode info
        cv2.putText(frame, "MODE: HAND GESTURE DETECTION",
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Hands Detected: {len(gestures)}",
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        metadata = {
            "mode": "gesture",
            "gestures": len(gestures),
            "gesture_data": [{"gesture": g.get("gesture", "Unknown")} for g in gestures],
            "threat_level": "SAFE"
        }
        
        return frame, metadata
    
    def _process_threat_frame(self, frame: np.ndarray, now: float) -> Tuple[np.ndarray, Dict]:
        """Process frame for threat detection"""
        # Skip frames for performance
        if self.frame_id % self.FRAME_SKIP != 0:
            return frame, {"mode": "threat", "skipped": True}
        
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
    
    def get_frame(self) -> Tuple[Optional[np.ndarray], Dict]:
        """Get a single frame from camera"""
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
        return frame, {"status": "ok"}
    
    def process_image(self, image: np.ndarray, conf: float = None, iou: float = None) -> Tuple[List[Dict], np.ndarray]:
        """Process a single image and return detections and annotated image"""
        conf = conf or self.CONF
        iou = iou or self.IOU
        
        results = self.model(
            image,
            conf=conf,
            iou=iou,
            imgsz=self.IMG_SIZE,
            verbose=False
        )
        
        detections = []
        if results[0].boxes is not None:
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
        
        # Create annotated image
        try:
            annotated = results[0].plot()
        except Exception:
            annotated = image.copy()
        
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
    
    def get_status(self) -> Dict:
        """Get current system status"""
        return {
            "running": self.running,
            "mode": self.mode,
            "camera_source": self.camera_source,
            "mobile_ip": self.mobile_ip,
            "model_loaded": self.model is not None,
            "total_tracked_objects": len(self.object_state)
        }
    
    def start(self):
        """Start the detection service"""
        self.running = True
    
    def stop(self):
        """Stop the detection service"""
        self.running = False
    
    def release(self):
        """Release resources"""
        if self.cap:
            self.cap.release()
        self.hand_detector.release()
        self.running = False