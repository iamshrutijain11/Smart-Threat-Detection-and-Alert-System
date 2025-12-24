import cv2
import base64
import glob
import numpy as np
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from engine.threat_engine import ThreatEngine

router = APIRouter()

# This will be injected from main.py
def get_threat_engine():
    from backend.main import threat_engine
    return threat_engine

@router.post("/start")
def start_detection(engine: ThreatEngine = Depends(get_threat_engine)):
    engine.start()
    return {"message": "Detection started", "status": engine.get_status()}

@router.post("/stop")
def stop_detection(engine: ThreatEngine = Depends(get_threat_engine)):
    engine.stop()
    return {"message": "Detection stopped", "status": engine.get_status()}

@router.post("/switch-mode")
def switch_mode(engine: ThreatEngine = Depends(get_threat_engine)):
    mode = engine.switch_mode()
    return {"mode": mode}

@router.get("/frame")
def get_frame(engine: ThreatEngine = Depends(get_threat_engine)):
    if not engine.running:
        return {"error": "Engine not running"}

    # For now, return mock data since WebSocket will handle real frames
    return {
        "mode": engine.mode,
        "objects": 0,
        "gestures": [],
        "running": engine.running
    }

@router.get("/status")
def get_status(engine: ThreatEngine = Depends(get_threat_engine)):
    return {
        "running": engine.running,
        "mode": engine.mode,
        "status": "active" if engine.running else "idle"
    }

@router.post("/infer")
async def infer_image(
    file: UploadFile = File(...),
    conf: float = Query(0.45, ge=0.0, le=1.0),
    iou: float = Query(0.5, ge=0.0, le=1.0),
    engine: ThreatEngine = Depends(get_threat_engine)
):
    contents = await file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image file")

    detections, annotated = engine.infer_image(img, conf=conf, iou=iou)

    # encode annotated image to base64 jpg
    _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
    img_b64 = base64.b64encode(buffer).decode('utf-8')

    return {"detections": detections, "annotated": img_b64, "model": engine.get_model_info()}

@router.get("/model")
def get_model(engine: ThreatEngine = Depends(get_threat_engine)):
    return engine.get_model_info()

@router.post("/model/switch")
def switch_model(model_path: str, engine: ThreatEngine = Depends(get_threat_engine)):
    try:
        engine.reload_model(model_path)
        return {"message": "model reloaded", "model": model_path}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model file not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model/list")
def list_models():
    files = glob.glob("models/*.pt")
    return {"models": files}
