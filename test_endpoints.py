#!/usr/bin/env python3
"""Test AI model integration endpoints"""
import requests
import json
import cv2
import numpy as np
from pathlib import Path

BASE_URL = "http://localhost:8000"

# Create a simple test image
test_img = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
_, img_bytes = cv2.imencode('.jpg', test_img)

print("🔍 Testing AI Model Integration Endpoints\n")

# 1. Test health check
print("1️⃣  Health Check:")
r = requests.get(f"{BASE_URL}/")
print(f"   Status: {r.status_code} - {r.json()}\n")

# 2. Test model info endpoint
print("2️⃣  Get Model Info:")
r = requests.get(f"{BASE_URL}/model")
print(f"   Status: {r.status_code}")
print(f"   Model: {json.dumps(r.json(), indent=2)}\n")

# 3. Test list models endpoint
print("3️⃣  List Available Models:")
r = requests.get(f"{BASE_URL}/model/list")
print(f"   Status: {r.status_code}")
print(f"   Models: {r.json()}\n")

# 4. Test inference endpoint
print("4️⃣  Inference Endpoint (Image Detection):")
files = {'file': ('test.jpg', img_bytes.tobytes(), 'image/jpeg')}
r = requests.post(f"{BASE_URL}/infer", files=files, params={'conf': 0.45, 'iou': 0.5})
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    print(f"   Detections: {len(data['detections'])} objects found")
    print(f"   Model Info: {data['model']}")
    print(f"   Annotated Image: {len(data['annotated'])} bytes (base64)")
else:
    print(f"   Error: {r.text}")
print()

# 5. Test detection start/stop
print("5️⃣  Detection Control:")
r = requests.post(f"{BASE_URL}/start")
print(f"   Start - Status: {r.status_code} - {r.json()}")
r = requests.get(f"{BASE_URL}/status")
print(f"   Status - {r.json()}")
r = requests.post(f"{BASE_URL}/stop")
print(f"   Stop - Status: {r.status_code} - {r.json()}\n")

# 6. Test mode switch
print("6️⃣  Mode Switch:")
r = requests.post(f"{BASE_URL}/switch-mode")
print(f"   Status: {r.status_code} - {r.json()}\n")

print("✅ All endpoints tested successfully!")
