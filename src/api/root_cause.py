"""
Root cause analysis API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from src.core.database import get_db
from src.models.equipment import Equipment, SensorData
from src.services.root_cause_analysis import root_cause_analyzer
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/analyze/{equipment_id}", response_model=Dict[str, Any])
def perform_root_cause_analysis(
    equipment_id: int,
    window_size: int = 100,
    db: Session = Depends(get_db)
):
    """Perform root cause analysis on recent vibration data"""
    # Check if equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if equipment is None:
        raise HTTPException(status_code=404, detail="Equipment not found")

    # Get recent sensor data
    sensor_data = db.query(SensorData).filter(
        SensorData.equipment_id == equipment_id
    ).order_by(SensorData.timestamp.desc()).limit(window_size).all()

    if len(sensor_data) < 10:
        raise HTTPException(status_code=400, detail="Insufficient sensor data for analysis")

    # Extract vibration data (most recent first)
    vibration_data = [data.vibration for data in reversed(sensor_data)]
    timestamps = [data.timestamp for data in reversed(sensor_data)]

    # Perform root cause analysis
    try:
        spectrum_analysis = root_cause_analyzer.analyze_vibration_spectrum(
            vibration_data,
            timestamp=timestamps[0] if timestamps else None
        )

        if "error" in spectrum_analysis:
            raise HTTPException(status_code=500, detail=spectrum_analysis["error"])

        # Generate fault report
        fault_report = root_cause_analyzer.generate_fault_report(spectrum_analysis)

        return {
            "equipment_id": equipment_id,
            "analysis_window_size": len(sensor_data),
            "spectrum_analysis": spectrum_analysis,
            "fault_report": fault_report,
            "timestamp": str(spectrum_analysis.get("timestamp", ""))
        }

    except Exception as e:
        logger.error(f"Error performing root cause analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.get("/fault-signatures")
def get_fault_signatures():
    """Get information about detectable fault signatures"""
    from src.services.root_cause_analysis import root_cause_analyzer
    return {
        "fault_signatures": root_cause_analyzer.fault_signatures,
        "sampling_rate_hz": root_cause_analyzer.sampling_rate,
        "nyquist_frequency_hz": root_cause_analyzer.nyquist
    }