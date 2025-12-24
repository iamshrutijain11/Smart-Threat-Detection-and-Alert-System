import cv2
import time
import numpy as np
import os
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
    "benign": (0, 255, 0),  # Changed to green for normal objects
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
gesture_mode = False  # False = Threat Detection, True = Hand Gesture Mode

# ================= CAMERA SETUP =================
MOBILE_IP = "http://192.168.1.45:8080"  # Updated with your phone's IP  

cap = None
camera_source = "Webcam"

if MOBILE_IP.strip():
    print("[INFO] Trying mobile camera...")
    # Use CAP_FFMPEG backend with specific options to handle stream errors
    cap = cv2.VideoCapture(MOBILE_IP + "/video", cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    cap.set(cv2.CAP_PROP_FPS, 30)  # Request higher FPS
    time.sleep(2)  # Increased wait time for connection

    ret, test_frame = cap.read()
    if ret and test_frame is not None:
        camera_source = "Mobile"
        print("[OK] Mobile camera connected")
    else:
        print("[WARN] Mobile camera failed, switching to webcam")
        cap.release()
        cap = None

if cap is None:
    cap = cv2.VideoCapture(0)
    camera_source = "Webcam"
    print("[OK] Webcam connected")

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
cap.set(cv2.CAP_PROP_FPS, 30)  # Request higher FPS

if not cap.isOpened():
    print("Camera error")
    exit()

# ================= STATE =================
object_state = {}
frame_id = 0
prev_time = time.time()

print("SMART THREAT DETECTION SYSTEM RUNNING")
print("Camera Source:", camera_source)
print("Press 'q' to quit")
print("Press 'h' to toggle Hand Gesture Mode")

# ================= LOOP =================
while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        print("[WARN] Frame not received, retrying...")
        # Try to reconnect if using mobile camera
        if camera_source == "Mobile":
            cap.release()
            time.sleep(0.5)
            cap = cv2.VideoCapture(MOBILE_IP + "/video", cv2.CAP_FFMPEG)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FPS, 30)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            continue
        else:
            break

    frame_id += 1
    if frame_id % FRAME_SKIP != 0:
        continue

    # Validate frame before processing
    if frame.size == 0:
        continue
        
    frame = cv2.resize(frame, (640, 480))
    now = time.time()

    # ================= HAND GESTURE MODE =================
    if gesture_mode:
        # Process hand gestures
        frame, gestures = hand_detector.process_frame(frame)
        frame = hand_detector.draw_gestures(frame, gestures)
        
        # Display mode info
        cv2.putText(frame, "MODE: HAND GESTURE DETECTION",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        cv2.putText(frame, f"Hands Detected: {len(gestures)}",
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Display instructions
        cv2.putText(frame, "Press 'h' to switch to Threat Detection",
                    (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    # ================= THREAT DETECTION MODE =================
    else:
        results = model(
            frame,
            conf=CONF,
            iou=IOU,
            imgsz=IMG_SIZE,
            verbose=False
        )

        persons = []
        objects = []

        if results[0].boxes is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            
            # Generate simple IDs based on box positions for tracking
            for i, (box, cls) in enumerate(zip(boxes, clss)):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                name = model.names[cls]
                
                # Use a simple ID based on position and class
                tid = hash((int(cx/50), int(cy/50), name)) % 10000

                if tid not in object_state:
                    object_state[tid] = {"last_seen": now, "alerted": False, "saved": False}

                objects.append((tid, name, (x1,y1,x2,y2), (cx,cy)))

                if name == "person":
                    persons.append((cx,cy))

        threat_level = "SAFE"

        for tid, name, box, center in objects:
            x1,y1,x2,y2 = box
            cx,cy = center

            if name == "person":
                cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["person"],2)
                cv2.putText(frame,"Person",(x1,y1-6),
                            cv2.FONT_HERSHEY_SIMPLEX,0.5,COLORS["person"],2)
                
                # Save person images
                if not object_state[tid]["saved"]:
                    cv2.imwrite(f"{PERSON_DIR}/person_{tid}.jpg", frame)
                    object_state[tid]["saved"] = True
                continue

            if name in WEAPON_CLASSES:
                cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["weapon"],3)
                cv2.putText(frame,f"WEAPON: {name.upper()}",
                            (x1,y1-8),cv2.FONT_HERSHEY_SIMPLEX,0.6,COLORS["weapon"],2)
                threat_level = "CRITICAL"

                if not object_state[tid]["alerted"]:
                    cv2.imwrite(f"{WEAPON_DIR}/WEAPON_{name}_{tid}.jpg", frame)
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
                    label = f"{name} | ATTENDED"
                elif t > HIGH_TIME:
                    color = COLORS["high"]
                    label = f"{name} | UNATTENDED {int(t)}s"
                    threat_level = "HIGH"
                elif t > MED_TIME:
                    color = COLORS["medium"]
                    label = f"{name} | SUSPICIOUS {int(t)}s"
                else:
                    color = COLORS["bag"]
                    label = f"{name}"

                cv2.rectangle(frame,(x1,y1),(x2,y2),color,3)
                cv2.putText(frame,label,(x1,y1-8),
                            cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)
                
                # Save bag images
                if not object_state[tid]["saved"]:
                    cv2.imwrite(f"{BAG_DIR}/{name}_{tid}.jpg", frame)
                    object_state[tid]["saved"] = True
                continue

            # Normal objects - green frame
            cv2.rectangle(frame,(x1,y1),(x2,y2),COLORS["benign"],2)
            cv2.putText(frame,name,(x1,y1-5),
                        cv2.FONT_HERSHEY_SIMPLEX,0.5,COLORS["benign"],2)
            
            # Save normal object images
            if not object_state[tid]["saved"]:
                cv2.imwrite(f"{NORMAL_DIR}/{name}_{tid}.jpg", frame)
                object_state[tid]["saved"] = True

        fps = 1 / (now - prev_time) if now != prev_time else 0
        prev_time = now

        cv2.putText(frame,f"THREAT: {threat_level}",
                    (10,30),cv2.FONT_HERSHEY_SIMPLEX,0.7,
                    (0,0,255) if threat_level!="SAFE" else (0,255,0),2)

        cv2.putText(frame,f"FPS: {int(fps)} | Source: {camera_source}",
                    (10,60),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),1)
        
        # Display mode switch instruction
        cv2.putText(frame, "Press 'h' for Hand Gesture Mode",
                    (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    cv2.imshow("SMART THREAT DETECTION", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('h'):
        gesture_mode = not gesture_mode
        mode_name = "Hand Gesture" if gesture_mode else "Threat Detection"
        print(f"[MODE] Switched to {mode_name} Mode")

cap.release()
hand_detector.release()
cv2.destroyAllWindows()
print("System stopped.")
print(f"Persons saved to: {PERSON_DIR}")
print(f"Weapons saved to: {WEAPON_DIR}")
print(f"Bags saved to: {BAG_DIR}")
print(f"Normal objects saved to: {NORMAL_DIR}")