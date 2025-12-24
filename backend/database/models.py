from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class Alert(BaseModel):
    id: str
    camera_id: str
    timestamp: datetime
    threat_level: str
    object_type: str
    location: dict
    snapshot_url: str
    status: str = "ACTIVE"
    resolved_by: Optional[str] = None
    resolved_at: Optional[datetime] = None

class Camera(BaseModel):
    id: str
    name: str
    location: str
    rtsp_url: str
    status: str = "ACTIVE"
    zone: str  # campus, metro, mall, etc.

class ThreatLog(BaseModel):
    id: str
    alert_id: str
    detection_data: dict
    analysis_result: dict
    timestamp: datetime