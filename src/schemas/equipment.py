"""
Pydantic schemas for equipment
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EquipmentBase(BaseModel):
    name: str
    description: Optional[str] = None
    equipment_type: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = "active"

class EquipmentCreate(EquipmentBase):
    pass

class EquipmentUpdate(EquipmentBase):
    pass

class EquipmentResponse(EquipmentBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True