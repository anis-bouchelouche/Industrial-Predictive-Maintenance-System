"""
Pydantic schemas for alerts
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AlertBase(BaseModel):
    equipment_id: int
    alert_type: str
    severity: str  # low, medium, high, critical
    message: str
    is_resolved: Optional[bool] = False

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    alert_type: Optional[str] = None
    severity: Optional[str] = None
    message: Optional[str] = None
    is_resolved: Optional[bool] = None

class AlertResponse(AlertBase):
    id: int
    timestamp: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True