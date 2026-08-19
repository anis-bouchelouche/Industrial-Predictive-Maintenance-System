"""
Pydantic schemas for predictions
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class PredictionBase(BaseModel):
    equipment_id: int
    failure_probability: float
    model_used: Optional[str] = None

class PredictionCreate(PredictionBase):
    pass

class PredictionResponse(PredictionBase):
    id: int
    prediction_time: datetime
    predicted_failure_time: Optional[datetime] = None
    individual_predictions: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class PredictionRequest(BaseModel):
    equipment_id: int