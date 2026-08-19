"""
Data collection service for industrial sensors
"""

import asyncio
import random
import logging
from datetime import datetime, timedelta
from typing import List
from sqlalchemy.orm import Session
from src.core.database import SessionLocal
from src.models.equipment import Equipment, SensorData
from src.core.config import settings
import numpy as np

logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self):
        self.running = False
        self.equipment_list: List[Equipment] = []

    async def start(self):
        """Start the data collection service"""
        self.running = True
        logger.info("Starting data collection service")

        # Load equipment from database
        db = SessionLocal()
        try:
            self.equipment_list = db.query(Equipment).filter(Equipment.status == "active").all()
        finally:
            db.close()

        if not self.equipment_list:
            logger.warning("No active equipment found. Creating sample equipment.")
            await self.create_sample_equipment()
            db = SessionLocal()
            try:
                self.equipment_list = db.query(Equipment).filter(Equipment.status == "active").all()
            finally:
                db.close()

        # Start collection loop
        while self.running:
            await self.collect_sensor_data()
            await asyncio.sleep(settings.DATA_COLLECTION_INTERVAL)

    async def stop(self):
        """Stop the data collection service"""
        self.running = False
        logger.info("Stopping data collection service")

    async def create_sample_equipment(self):
        """Create sample equipment for demonstration"""
        sample_equipment = [
            {
                "name": "Motor Pump A-101",
                "description": "Centrifugal pump for cooling water circulation",
                "equipment_type": "pump",
                "location": "Plant Floor - Section A",
                "status": "active"
            },
            {
                "name": "Conveyor Belt B-205",
                "description": "Material transport conveyor belt",
                "equipment_type": "conveyor",
                "location": "Assembly Line B",
                "status": "active"
            },
            {
                "name": "Hydraulic Press C-303",
                "description": "200-ton hydraulic press for metal forming",
                "equipment_type": "press",
                "location": "Fabrication Area C",
                "status": "active"
            }
        ]

        db = SessionLocal()
        try:
            for eq_data in sample_equipment:
                equipment = Equipment(**eq_data)
                db.add(equipment)
            db.commit()
            logger.info("Created sample equipment")
        except Exception as e:
            logger.error(f"Error creating sample equipment: {e}")
            db.rollback()
        finally:
            db.close()

    async def collect_sensor_data(self):
        """Collect sensor data from all equipment"""
        if not self.equipment_list:
            return

        db = SessionLocal()
        try:
            for equipment in self.equipment_list:
                # Generate realistic sensor data with some noise and occasional anomalies
                sensor_data = self.generate_sensor_data(equipment.id)
                db.add(sensor_data)

            db.commit()
            logger.debug(f"Collected sensor data for {len(self.equipment_list)} equipment")
        except Exception as e:
            logger.error(f"Error collecting sensor data: {e}")
            db.rollback()
        finally:
            db.close()

    def generate_sensor_data(self, equipment_id: int) -> SensorData:
        """Generate realistic sensor data for an equipment"""
        # Base values for different equipment types (would normally come from equipment config)
        base_temp = 45.0  # Celsius
        base_vibration = 2.5  # mm/s
        base_pressure = 150.0  # kPa
        base_current = 10.0  # Amps
        base_voltage = 415.0  # Volts

        # Add some random variation
        temperature = base_temp + random.uniform(-5, 5) + random.gauss(0, 0.5)
        vibration = base_vibration + random.uniform(-1, 1) + random.gauss(0, 0.2)
        pressure = base_pressure + random.uniform(-20, 20) + random.gauss(0, 5)
        current = base_current + random.uniform(-2, 2) + random.gauss(0, 0.5)
        voltage = base_voltage + random.uniform(-10, 10) + random.gauss(0, 2)

        # Occasionally introduce anomalies to simulate developing faults
        if random.random() < 0.05:  # 5% chance of anomaly
            # Simulate increasing vibration (bearing wear)
            vibration *= random.uniform(1.5, 3.0)
            temperature += random.uniform(5, 15)

        if random.random() < 0.03:  # 3% chance of pressure anomaly
            pressure *= random.uniform(0.7, 1.3)  # Leak or blockage

        return SensorData(
            equipment_id=equipment_id,
            temperature=round(temperature, 2),
            vibration=round(vibration, 2),
            pressure=round(pressure, 2),
            current=round(current, 2),
            voltage=round(voltage, 2)
        )

# Global collector instance
collector = DataCollector()

async def start_data_collection():
    """Function to start data collection (called from main app)"""
    await collector.start()