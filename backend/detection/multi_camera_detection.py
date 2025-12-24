import cv2
import time
import numpy as np
import os
import threading
from ultralytics import YOLO
from hand_gesture_detector import HandGestureDetector

# ================= CONFIG =================
CONF = 0.45
IOU = 0.5
IMG_SIZE = 640

FRAME_SKIP = 2
PROXIMITY_THRESHOLD = 150

LOW_TIME = 10
MED_TIME = 25
HIGH_TIME = 45

SNAPSHOT_DIR = "saved_frames"
WEAPON_DIR = os.path.join(SNAPSHOT_DIR, "weapons")
BAG_DIR = os.path.join(SNAPSHOT_DIR, "bags")
NORMAL_DIR = os.path.join(SNAPSHOT_DIR, "normal_objects")
PERSON_DIR = os.path.join(SNAPSHOT_DIR, "persons")

os.makedirs(WEAPON_DIR, exist_ok=True)
os.makedirs(BAG_DIR, exist_ok=True)
os.makedirs(NORMAL_DIR, exist_ok=True)
os.makedirs(PERSON_DIR, exist_ok=True)

# ================= COLORS (BGR) =================
COLORS = {
    "person": (0, 165, 255),
    "bag": (255, 0, 255),
    "weapon": (0, 0, 255),
    "benign": (0, 255, 0),
    "attended": (0, 255, 0),
    "medium": (0, 255, 255),
    "high": (0, 0, 255)
}

# ================= OBJECT GROUPS =================
BAG_CLASSES = ["backpack", "handbag", "suitcase"]
WEAPON_CLASSES = ["knife", "scissors"]
OBJECT_CLASSES = ["phone", "laptop", "watch", "wallet", "purse", "backpack", "handbag", "suitcase", "knife", "scissors"]

# ================= MODEL =================
model = YOLO("../../models/yolov8n.pt")

# ================= HAND GESTURE DETECTOR =================
hand_detector = HandGestureDetector()
gesture_mode = False

# ================= CAMERA CONFIGURATIONS =================
CAMERA_CONFIGS = [
    {
        "name": "Phone Back Camera",
        "url": "http://192.168.1.45:8080/video",
        "type": "mobile_back"
    },
    {
        "name": "Phone Front Camera", 
        "url": "http://192.168.1.45:8080/videofeed",  # Alternative endpoint for front camera
        "type": "mobile_front"
    },
    {
        "name": "Webcam",
        "url": 0,  # Default webcam
        "type": "webcam"
    },
    {
        "name": "External USB Camera",
        "url": 1,  # Second USB camera if available
        "type": "usb"
    }
]

class CameraManager:
    def __init__(self):
        self.cameras = {}
        self.active_cameras = []
        self.object_states = {}  # Separate state for each camera
        
    def test_camera(self, config):
        """Test if a camera is available"""
        try:
            if isinstance(config["url"], str):
                # Network camera
                cap = cv2.VideoCapture(config["url"], cv2.CAP_FFMPEG)
            else:
                # Local camera (webcam/USB)
                cap = cv2.VideoCapture(config["url"])
                
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FPS, 30)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            if isinstance(config["url"], str):
                time.sleep(2)  # Wait for network cameras
                
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"✅ {config['name']} - Available")
                return cap
            else:
                cap.release()
                return None
        except Exception as e:
            print(f"❌ {config['name']} - Failed: {e}")
            return None
    
    def initialize_cameras(self):
        """Initialize all available cameras"""
        print("=== INITIALIZING CAMERAS ===")
        
        for i, config in enumerate(CAMERA_CONFIGS):
            print(f"Testing {config['name']}...")
            cap = self.test_camera(config)
            
            if cap:
                camera_id = f"cam_{i}"
                self.cameras[camera_id] = {
                    "cap": cap,
                    "config": config,
                    "frame_id": 0,
                    "last_frame": None
                }
                self.active_cameras.append(camera_id)
                self.object_states[camera_id] = {}
                
        print(f"\n✅ {len(self.active_cameras)} cameras initialized:")
        for cam_id in self.active_cameras:
            print(f"   - {self.cameras[cam_id]['config']['name']}")
            
        return len(self.active_cameras) > 0
    
    def get_frame(self, camera_id):
        """Get frame from specific camera"""
        if camera_id not in self.cameras:
            return None, None
            
        camera = self.cameras[camera_id]
        cap = camera["cap"]
        
        ret, frame = cap.read()
        if ret and frame is not None:
            camera["frame_id"] += 1
            camera["last_frame"] = frame.copy()
            return True, frame
        else:
            # Try to reconnect network cameras
            if isinstance(camera["config"]["url"], str):
                print(f"[WARN] {camera['config']['name']} disconnected, trying to reconnect...")
                cap.release()
                new_cap = self.test_camera(camera["config"])
                if new_cap:
                    camera["cap"] = new_cap
                    ret, frame = new_cap.read()
                    if ret:
                        return True, frame
            return False, None
    
    def release_all(self):
        """Release all cameras"""
        for camera in self.cameras.values():
            camera["cap"].release()

def process_camera_frame(camera_manager, camera_id, gesture_mode):
    """Process a single camera frame"""
    camera = camera_manager.cameras[camera_id]
    config = camera["config"]
    
    ret, frame = camera_manager.get_frame(camera_id)
    if not ret:
        return None
    
    # Skip frames for performance
    if camera["frame_id"] % FRAME_SKIP != 0:
        return frame
    
    frame = cv2.resize(frame, (640, 480))
    now = time.time()
    
    # Add camera label
    cv2.putText(frame, config["name"], (10, 25), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    if gesture_mode:
        # Hand gesture mode
        frame, gestures = hand_detector.process_frame(frame)
        frame = hand_detector.draw_gestures(frame, gestures)
        
        cv2.putText(frame, "MODE: HAND GESTURE", (10, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        cv2.putText(frame, f"Hands: {len(gestures)}", (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    else:
        # Threat detection mode
        results = model(frame, conf=CONF, iou=IOU, imgsz=IMG_SIZE, verbose=False)
        
        persons = []
        objects = []
        object_state = camera_manager.object_states[camera_id]
        
        if results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            
            for i, (box, cls) in enumerate(zip(boxes, clss)):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                name = model.names[cls]
                
                # Create unique ID for this camera
                tid = hash((int(cx/50), int(cy/50), name, camera_id)) % 10000
                
                if tid not in object_state:
                    object_state[tid] = {"last_seen": now, "alerted": False, "saved": False}
                
                objects.append((tid, name, (x1,y1,x2,y2), (cx,cy)))
                
                if name == "person":
                    persons.append((cx,cy))
        
        # Process detections
        threat_level = "SAFE"
        
        for tid, name, box, center in objects:
            x1,y1,x2,y2 = box
            cx,cy = center
            
            if name == "person":
                cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["person"],2)
                cv2.putText(frame,"Person",(x1,y1-6),
                            cv2.FONT_HERSHEY_SIMPLEX,0.4,COLORS["person"],1)
                
                if not object_state[tid]["saved"]:
                    cv2.imwrite(f"{PERSON_DIR}/person_{camera_id}_{tid}.jpg", frame)
                    object_state[tid]["saved"] = True
                continue
            
            if name in WEAPON_CLASSES:
                cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["weapon"],2)
                cv2.putText(frame,f"WEAPON: {name.upper()}",(x1,y1-8),
                            cv2.FONT_HERSHEY_SIMPLEX,0.4,COLORS["weapon"],1)
                threat_level = "CRITICAL"
                
                if not object_state[tid]["alerted"]:
                    cv2.imwrite(f"{WEAPON_DIR}/WEAPON_{name}_{camera_id}_{tid}.jpg", frame)
                    object_state[tid]["alerted"] = True
                continue
            
            if name in BAG_CLASSES:
                attended = False
                for px,py in persons:
                    if np.hypot(cx-px, cy-py) < PROXIMITY_THRESHOLD:
                        object_state[tid]["last_seen"] = now
                        attended = True
                        break
                
                t = now - object_state[tid]["last_seen"]
                
                if attended:
                    color = COLORS["attended"]
                    label = f"{name}"
                elif t > HIGH_TIME:
                    color = COLORS["high"]
                    label = f"{name} UNATTENDED {int(t)}s"
                    threat_level = "HIGH"
                elif t > MED_TIME:
                    color = COLORS["medium"]
                    label = f"{name} SUSPICIOUS {int(t)}s"
                else:
                    color = COLORS["bag"]
                    label = f"{name}"
                
                cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
                cv2.putText(frame,label,(x1,y1-8),
                            cv2.FONT_HERSHEY_SIMPLEX,0.4,color,1)
                
                if not object_state[tid]["saved"]:
                    cv2.imwrite(f"{BAG_DIR}/{name}_{camera_id}_{tid}.jpg", frame)
                    object_state[tid]["saved"] = True
                continue
            
            # Normal objects
            cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["benign"],1)
            cv2.putText(frame,name,(x1,y1-5),
                        cv2.FONT_HERSHEY_SIMPLEX,0.4,COLORS["benign"],1)
            
            if not object_state[tid]["saved"]:
                cv2.imwrite(f"{NORMAL_DIR}/{name}_{camera_id}_{tid}.jpg", frame)
                object_state[tid]["saved"] = True
        
        # Display threat level
        threat_color = (0,0,255) if threat_level != "SAFE" else (0,255,0)
        cv2.putText(frame, f"THREAT: {threat_level}", (10, 460), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, threat_color, 2)
    
    return frame

def main():
    """Main multi-camera detection loop"""
    camera_manager = CameraManager()
    
    if not camera_manager.initialize_cameras():
        print("❌ No cameras available!")
        return
    
    print(f"\n🚀 MULTI-CAMERA THREAT DETECTION RUNNING")
    print("Controls:")
    print("  'q' - Quit")
    print("  'h' - Toggle Hand Gesture Mode")
    print("  '1-4' - Focus on specific camera")
    print("  'a' - Show all cameras")
    
    gesture_mode = False
    display_mode = "all"  # "all" or specific camera index
    prev_time = time.time()
    
    try:
        while True:
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if current_time != prev_time else 0
            prev_time = current_time
            
            frames = []
            
            # Process each camera
            for i, camera_id in enumerate(camera_manager.active_cameras):
                frame = process_camera_frame(camera_manager, camera_id, gesture_mode)
                if frame is not None:
                    # Add FPS info
                    cv2.putText(frame, f"FPS: {int(fps)}", (500, 25), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    frames.append((f"Camera {i+1}", frame))
            
            if not frames:
                print("No frames available")
                break
            
            # Display logic
            if display_mode == "all" and len(frames) > 1:
                # Create grid layout for multiple cameras
                if len(frames) == 2:
                    # Side by side
                    combined = np.hstack([frames[0][1], frames[1][1]])
                elif len(frames) == 3:
                    # 2 on top, 1 on bottom
                    top = np.hstack([frames[0][1], frames[1][1]])
                    bottom = np.hstack([frames[2][1], np.zeros_like(frames[2][1])])
                    combined = np.vstack([top, bottom])
                elif len(frames) >= 4:
                    # 2x2 grid
                    top = np.hstack([frames[0][1], frames[1][1]])
                    bottom = np.hstack([frames[2][1], frames[3][1] if len(frames) > 3 else np.zeros_like(frames[2][1])])
                    combined = np.vstack([top, bottom])
                else:
                    combined = frames[0][1]
                
                cv2.imshow("Multi-Camera Threat Detection", combined)
            else:
                # Show single camera
                if display_mode.isdigit():
                    cam_idx = int(display_mode) - 1
                    if 0 <= cam_idx < len(frames):
                        cv2.imshow("Multi-Camera Threat Detection", frames[cam_idx][1])
                else:
                    cv2.imshow("Multi-Camera Threat Detection", frames[0][1])
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('h'):
                gesture_mode = not gesture_mode
                mode_name = "Hand Gesture" if gesture_mode else "Threat Detection"
                print(f"[MODE] Switched to {mode_name} Mode")
            elif key == ord('a'):
                display_mode = "all"
                print("[DISPLAY] Showing all cameras")
            elif key in [ord('1'), ord('2'), ord('3'), ord('4')]:
                display_mode = chr(key)
                print(f"[DISPLAY] Focusing on camera {display_mode}")
    
    except KeyboardInterrupt:
        print("\nStopping...")
    
    finally:
        camera_manager.release_all()
        hand_detector.release()
        cv2.destroyAllWindows()
        
        print("Multi-camera system stopped.")
        print(f"Results saved to:")
        print(f"  Persons: {PERSON_DIR}")
        print(f"  Weapons: {WEAPON_DIR}")
        print(f"  Bags: {BAG_DIR}")
        print(f"  Objects: {NORMAL_DIR}")

if __name__ == "__main__":
    main()