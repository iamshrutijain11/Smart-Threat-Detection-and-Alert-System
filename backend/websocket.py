import asyncio
import cv2
import base64
import json
from fastapi import WebSocket, WebSocketDisconnect
from typing import List
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

class VideoStreamer:
    def __init__(self, threat_engine):
        self.threat_engine = threat_engine
        self.is_streaming = False
        
    async def start_streaming(self):
        self.is_streaming = True
        logger.info("Starting video stream with integrated threat detection")
        
        while self.is_streaming and len(manager.active_connections) > 0:
            try:
                # Get live frame from threat engine (includes camera management)
                frame, metadata = self.threat_engine.get_live_frame()
                
                if frame is None:
                    # Send error status
                    error_message = json.dumps({
                        "type": "error",
                        "message": metadata.get("error", "Camera not available")
                    })
                    await manager.broadcast(error_message)
                    await asyncio.sleep(1)  # Wait before retry
                    continue
                
                # Encode frame to base64
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
                
                # Send frame and metadata
                message = json.dumps({
                    "type": "frame",
                    "data": frame_base64,
                    "metadata": metadata,
                    "timestamp": asyncio.get_event_loop().time()
                })
                
                await manager.broadcast(message)
                await asyncio.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Error in video streaming: {e}")
                await asyncio.sleep(0.1)
            
    def stop_streaming(self):
        self.is_streaming = False
        logger.info("Video streaming stopped")

streamer = None

async def websocket_endpoint(websocket: WebSocket, threat_engine):
    global streamer
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "start_stream":
                logger.info("Starting video stream requested")
                if not streamer:
                    streamer = VideoStreamer(threat_engine)
                if not streamer.is_streaming:
                    # Start the threat engine
                    threat_engine.start()
                    asyncio.create_task(streamer.start_streaming())
                    
            elif message["type"] == "stop_stream":
                logger.info("Stopping video stream requested")
                if streamer:
                    streamer.stop_streaming()
                threat_engine.stop()
                    
            elif message["type"] == "switch_mode":
                logger.info("Mode switch requested")
                new_mode = threat_engine.switch_mode()
                response = json.dumps({
                    "type": "mode_switched",
                    "mode": new_mode
                })
                await manager.send_personal_message(response, websocket)
                
            elif message["type"] == "get_status":
                status = threat_engine.get_status()
                response = json.dumps({
                    "type": "status",
                    "data": status
                })
                await manager.send_personal_message(response, websocket)
                
            elif message["type"] == "ping":
                await manager.send_personal_message(
                    json.dumps({"type": "pong"}), websocket
                )
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        if streamer and len(manager.active_connections) == 0:
            streamer.stop_streaming()
            threat_engine.stop()