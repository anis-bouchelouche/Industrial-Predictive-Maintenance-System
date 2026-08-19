"""
Prediction API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict
from src.core.database import get_db
from src.models.equipment import Equipment, Prediction
from src.services.model_training import model_service
from src.schemas.prediction import PredictionCreate, PredictionResponse, PredictionRequest
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/predict", response_model=PredictionResponse)
def create_prediction(
    prediction_request: PredictionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a failure prediction for equipment"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == prediction_request.equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    # Get prediction from model service
    prediction_result = model_service.predict_failure(prediction_request.equipment_id)

    # Create prediction record (already done in predict_failure, but we'll create a clean response)
    prediction_response = PredictionResponse(
        equipment_id=prediction_result["equipment_id"],
        failure_probability=prediction_result["failure_probability"],
        prediction_time=prediction_result["prediction_time"],
        predicted_failure_time=prediction_result.get("predicted_failure_time"),
        model_used=prediction_result.get("model_used", "unknown"),
        individual_predictions=prediction_result.get("individual_predictions", {})
    )

    # Trigger alert if probability is high (in background)
    if prediction_result["failure_probability"] > 0.7:
        background_tasks.add_task(
            check_and_create_alert,
            prediction_request.equipment_id,
            prediction_result["failure_probability"],
            db
        )

    return prediction_response

@router.get("/equipment/{equipment_id}", response_model=List[PredictionResponse])
def get_equipment_predictions(
    equipment_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get prediction history for equipment"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    predictions = db.query(Prediction).filter(
        Prediction.equipment_id == equipment_id
    ).order_by(Prediction.timestamp.desc()).offset(skip).limit(limit).all()

    return predictions

@router.get("/latest/{equipment_id}", response_model=PredictionResponse)
def get_latest_prediction(
    equipment_id: int,
    db: Session = Depends(get_db)
):
    """Get the latest prediction for equipment"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    prediction = db.query(Prediction).filter(
        Prediction.equipment_id == equipment_id
    ).order_by(Prediction.timestamp.desc()).first()

    if prediction is None:
        # Generate a new prediction if none exists
        prediction_result = model_service.predict_failure(equipment_id)
        return PredictionResponse(
            equipment_id=prediction_result["equipment_id"],
            failure_probability=prediction_result["failure_probability"],
            prediction_time=prediction_result["prediction_time"],
            predicted_failure_time=prediction_result.get("predicted_failure_time"),
            model_used=prediction_result.get("model_used", "unknown"),
            individual_predictions=prediction_result.get("individual_predictions", {})
        )

    return PredictionResponse(
        equipment_id=prediction.equipment_id,
        failure_probability=prediction.failure_probability,
        prediction_time=prediction.timestamp,
        predicted_failure_time=prediction.predicted_failure_time,
        model_used=prediction.model_version,
        individual_predictions={}  # Would need to parse features_used
    )

@router.post("/train/{equipment_id}")
def train_models_for_equipment(
    equipment_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Trigger model training for specific equipment"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    # Train models in background
    background_tasks.add_task(model_service.train_models, equipment_id)
    return {"message": f"Model training started for equipment {equipment_id}"}

def check_and_create_alert(equipment_id: int, failure_probability: float, db: Session):
    """Check if an alert should be created and create it"""
    from src.models.equipment import Alert
    from src.schemas.alert import AlertCreate

    # Check if there's already an unresolved alert for this equipment
    existing_alert = db.query(Alert).filter(
        Alert.equipment_id == equipment_id,
        Alert.is_resolved == False
    ).first()

    if not existing_alert:
        # Determine severity based on probability
        if failure_probability >= 0.9:
            severity = "critical"
        elif failure_probability >= 0.8:
            severity = "high"
        elif failure_probability >= 0.7:
            severity = "medium"
        else:
            severity = "low"

        alert_data = AlertCreate(
            equipment_id=equipment_id,
            alert_type="failure_warning",
            severity=severity,
            message=f"High failure probability detected: {failure_probability:.2%}"
        )

        # Create alert (simplified - in practice would use Alert CRUD operations)
        db_alert = Alert(**alert_data.dict())
        db.add(db_alert)
        db.commit()
        logger.warning(f"Created alert for equipment {equipment_id} with severity {severity}")