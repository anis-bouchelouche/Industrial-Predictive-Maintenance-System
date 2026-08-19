"""
Main FastAPI application for Industrial Predictive Maintenance System
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from contextlib import asynccontextmanager

# Import routers
from src.api import equipment, predictions, alerts, maintenance, explainability, root_cause, model_monitoring
from src.core.config import settings
from src.core.database import engine, Base
from src.services.data_collection import start_data_collection
from src.services.model_training import initialize_models

# Create database tables
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting Industrial Predictive Maintenance System...")

    # Initialize ML models
    await initialize_models()

    # Start background data collection
    background_tasks = BackgroundTasks()
    background_tasks.add_task(start_data_collection)

    yield

    # Shutdown
    print("Shutting down Industrial Predictive Maintenance System...")

app = FastAPI(
    title="Industrial Predictive Maintenance System",
    description="AI-powered predictive maintenance for industrial equipment",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(equipment.router, prefix="/api/v1/equipment", tags=["equipment"])
app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["predictions"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["alerts"])
app.include_router(maintenance.router, prefix="/api/v1/maintenance", tags=["maintenance"])
app.include_router(explainability.router, prefix="/api/v1/explainability", tags=["explainability"])
app.include_router(root_cause.router, prefix="/api/v1/root-cause", tags=["root-cause"])
app.include_router(model_monitoring.router, prefix="/api/v1/model-monitoring", tags=["model-monitoring"])

@app.get("/")
async def root():
    return {
        "message": "Industrial Predictive Maintenance System",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2026-08-19"}

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )