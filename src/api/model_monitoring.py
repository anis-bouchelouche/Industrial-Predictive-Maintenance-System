"""
Model performance monitoring API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Dict, Any
from src.services.model_monitoring import model_monitor
from src.services.model_training import model_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/performance", response_model=Dict[str, Any])
def get_model_performance():
    """Get current model performance metrics"""
    try:
        performance_report = model_monitor.get_performance_report()
        return performance_report
    except Exception as e:
        logger.error(f"Error getting model performance: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get performance metrics: {str(e)}")

@router.post("/trigger-retraining")
def trigger_model_retraining(background_tasks: BackgroundTasks):
    """Trigger model retraining based on performance monitoring"""
    if not model_monitor.should_trigger_retraining():
        return {
            "message": "Model retraining not currently recommended",
            "performance": model_monitor.get_performance_report()
        }

    # Trigger retraining in background
    background_tasks.add_task(model_service.train_models)
    return {
        "message": "Model retraining triggered",
        "performance": model_monitor.get_performance_report()
    }

@router.post("/simulate-outcome")
def simulate_actual_outcome(equipment_id: int, actual_failure: bool):
    """Simulate an actual outcome for monitoring purposes (for demo (would come from maintenance logs in reality)"""
    # In a real system, this would come from maintenance tickets or sensor confirmation
    # For demo purposes, we'll add it to the monitor
    # Find the most recent prediction for this equipment without an actual outcome
    # This is simplified - in reality you'd match by timestamp
    from datetime import datetime, timedelta

    # This is a simplified demo - in practice you'd have a proper outcome tracking system
    recent_cutoff = datetime.now() - timedelta(hours=24)

    # We would normally query the database for recent predictions
    # For this demo, we'll just add a simulated outcome
    model_monitor.add_prediction(
        equipment_id=equipment_id,
        prediction_prob=0.8 if actual_failure else 0.2,  # Simulate correlated prediction
        predicted_at=datetime.now() - timedelta(hours=1),
        actual_failure=actual_failure
    )

    return {
        "message": f"Simulated actual outcome recorded for equipment {equipment_id}",
        "actual_failure": actual_failure,
        "performance": model_monitor.get_performance_report()
    }