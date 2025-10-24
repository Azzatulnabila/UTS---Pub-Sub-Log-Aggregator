from pydantic import BaseModel, Field
from typing import Any, Dict
from datetime import datetime

class EventPayload(BaseModel):
    value: Any  # Bisa ganti sesuai payload riil

class Event(BaseModel):
    topic: str
    event_id: str
    timestamp: datetime
    source: str
    payload: Dict[str, Any]  # payload fleksibel

class Stats(BaseModel):
    received: int = 0
    unique_processed: int = 0
    duplicate_dropped: int = 0
    topics: list = []
