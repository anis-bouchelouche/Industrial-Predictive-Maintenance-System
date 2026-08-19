"""
SQLAlchemy models for equipment and related entities
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from src.core.database import Base

class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    equipment_type = Column(String(50))  # e.g., motor, pump, conveyor
    location = Column(String(100))
    installation_date = Column(DateTime)
    status = Column(String(20), default="active")  # active, maintenance, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    sensor_data = relationship("SensorData", back_populates="equipment")
    predictions = relationship("Prediction", back_populates="equipment")
    alerts = relationship("Alert", back_populates="equipment")
    maintenance_records = relationship("MaintenanceRecord", back_populates="equipment")

class SensorData(Base):
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    temperature = Column(Float)
    vibration = Column(Float)
    pressure = Column(Float)
    current = Column(Float)
    voltage = Column(Float)
    # Add more sensor types as needed

    # Relationships
    equipment = relationship("Equipment", back_populates="sensor_data")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    failure_probability = Column(Float)
    predicted_failure_time = Column(DateTime)  # Estimated time of failure
    model_version = Column(String(50))
    features_used = Column(Text)  # JSON string of features used for prediction

    # Relationships
    equipment = relationship("Equipment", back_populates="predictions")

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    alert_type = Column(String(50))  # e.g., failure_warning, maintenance_due
    severity = Column(String(20))  # low, medium, high, critical
    message = Column(Text)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime(timezone=True))

    # Relationships
    equipment = relationship("Equipment", back_populates="alerts")

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    maintenance_type = Column(String(50))  # preventive, corrective, predictive
    description = Column(Text)
    performed_by = Column(String(100))
    cost = Column(Float)
    downtime_hours = Column(Float)

    # Relationships
    equipment = relationship("Equipment", back_populates="maintenance_records")