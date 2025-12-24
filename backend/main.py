from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import router
from backend.websocket import websocket_endpoint
from engine.threat_engine import ThreatEngine

app = FastAPI(title="Smart Threat Detection Backend")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize threat engine
import os
model_path = os.environ.get("BACKEND_MODEL_PATH")
threat_engine = ThreatEngine(model_path=model_path)
if model_path:
    print(f"Using model from BACKEND_MODEL_PATH: {model_path}")

app.include_router(router)

@app.get("/")
def health():
    return {"status": "Backend running"}

@app.websocket("/ws")
async def websocket_route(websocket: WebSocket):
    await websocket_endpoint(websocket, threat_engine)
