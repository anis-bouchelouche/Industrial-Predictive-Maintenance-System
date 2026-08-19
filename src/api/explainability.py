"""
Explainability API endpoints for model interpretability
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any
from src.core.database import get_db
from src.models.equipment import Equipment
from src.services.explainability import explainer
from src.services.model_training import model_service
import numpy as np
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/explain/{equipment_id}", response_model=Dict[str, Any])
def explain_equipment_prediction(
    equipment_id: int,
    db: Session = Depends(get_db)
):
    """Generate SHAP explanation for equipment prediction"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    # Get recent sensor data for explanation
    try:
        # Get the same data used for prediction
        from datetime import datetime, timedelta
        cutoff_time = datetime.now() - timedelta(minutes=50 * 2)  # Using same logic as prediction

        sensor_data = db.query(SensorData).filter(
            SensorData.equipment_id == equipment_id,
            SensorData.timestamp >= cutoff_time
        ).order_by(SensorData.timestamp.desc()).limit(50).all()

        if len(sensor_data) < 10:
            raise HTTPException(status_code=400, detail="Insufficient sensor data for explanation")

        # Extract features (same as in prediction service)
        features = model_service.extract_features(list(reversed(sensor_data)))

        # Get explanation
        explanation = explainer.explain_prediction(features, 'random_forest')

        if "error" in explanation:
            # Try gradient boosting if random forest fails
            explanation = explainer.explain_prediction(features, 'gradient_boosting')

        return {
            "equipment_id": equipment_id,
            "explanation": explanation,
            "timestamp": datetime.now(),
            "sensor_data_points": len(sensor_data)
        }

    except Exception as e:
        logger.error(f"Error generating explanation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate explanation: {str(e)}")

@router.get("/feature-importance/{equipment_id}")
def get_feature_importance_trend(
    equipment_id: int,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Get feature importance trends over time"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    # Get sensor data for the specified time period
    from datetime import datetime, timedelta
    cutoff_time = datetime.now() - timedelta(hours=hours)

    sensor_data = db.query(SensorData).filter(
        SensorData.equipment_id == equipment_id,
        SensorData.timestamp >= cutoff_time
    ).order_by(SensorData.timestamp.asc()).all()

    if len(sensor_data) < 5:
        raise HTTPException(status_code=400, detail="Insufficient sensor data for trend analysis")

    # Sample data points for explanation (every Nth point to avoid too many computations)
    sample_interval = max(1, len(sensor_data) // 10)  # Get up to 10 samples
    sampled_data = sensor_data[::sample_interval][:10]  # Max 10 samples

    trends = []
    for data_point in sampled_data:
        # For simplicity, we'll explain using recent window around each point
        # In a real system, you'd want to explain predictions made at that time
        window_start = max(0, sensor_data.index(data_point) - 25)
        window_end = min(len(sensor_data), sensor_data.index(data_point) + 25)
        window_data = sensor_data[window_start:window_end]

        if len(window_data) >= 10:
            features = model_service.extract_features(list(reversed(window_data)))
            explanation = explainer.explain_prediction(features, 'random_forest')

            if "error" not in explanation:
                trends.append({
                    "timestamp": data_point.timestamp,
                    "top_features": explanation.get("top_5_features", {}),
                    "expected_value": explanation.get("expected_value", 0)
                })

    return {
        "equipment_id": equipment_id,
        "time_period_hours": hours,
        "trends": trends,
        "data_points_analyzed": len(sampled_data)
    }