import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import cv2
import json
import base64
import asyncio
from fastapi import WebSocket

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple state
state = {
    "running": False,
    "mode": "threat",
    "objects": 0
}

@app.get("/")
def health():
    return {"status": "Backend running"}

@app.get("/status")
def get_status():
    return {
        "running": state["running"],
        "mode": state["mode"],
        "status": "active" if state["running"] else "idle"
    }

@app.post("/start")
def start_detection():
    state["running"] = True
    return {"message": "Detection started"}

@app.post("/stop")
def stop_detection():
    state["running"] = False
    return {"message": "Detection stopped"}

@app.post("/switch-mode")
def switch_mode():
    state["mode"] = "gesture" if state["mode"] == "threat" else "threat"
    return {"mode": state["mode"]}

@app.get("/frame")
def get_frame():
    return {
        "mode": state["mode"],
        "objects": state["objects"],
        "gestures": [],
        "running": state["running"]
    }

if __name__ == "__main__":
    print("Starting Simple Backend...")
    uvicorn.run(app, host="0.0.0.0", port=8000)