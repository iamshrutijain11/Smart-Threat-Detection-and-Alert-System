from fastapi import FastAPI
import cv2
import os

from detection.yolo_detector import ThreatDetector
from threat_analysis.analyzer import ThreatAnalyzer

app = FastAPI(title="Smart Threat Detection API")

# Load models ONCE
detector = ThreatDetector()
analyzer = ThreatAnalyzer()

# Absolute path to test.jpg
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH = os.path.join(BASE_DIR, "test.jpg")

@app.get("/")
def root():
    return {"status": "Backend is running 🚀"}

@app.get("/detect")
def detect_from_image():
    frame = cv2.imread(IMAGE_PATH)

    if frame is None:
        return {"error": "test.jpg not found in backend folder"}

    detections = detector.detect(frame)

    results = []
    for d in detections:
        level = analyzer.analyze(d)
        results.append({
            **d,
            "threat_level": level.name
        })

    return results
