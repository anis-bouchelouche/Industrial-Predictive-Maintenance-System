"""
Configuration settings for the Industrial Predictive Maintenance System
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

class Settings:
    # API Settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Database Settings
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/predictive_maintenance"
    )

    # Redis Settings
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # ML Model Settings
    MODEL_PATH: str = os.getenv("MODEL_PATH", "./models")
    SEQUENCE_LENGTH: int = int(os.getenv("SEQUENCE_LENGTH", 50))
    PREDICTION_THRESHOLD: float = float(os.getenv("PREDICTION_THRESHOLD", 0.7))

    # Data Collection Settings
    DATA_COLLECTION_INTERVAL: int = int(os.getenv("DATA_COLLECTION_INTERVAL", 5))  # seconds
    MODBUS_TIMEOUT: int = int(os.getenv("MODBUS_TIMEOUT", 5))

    # Alert Settings
    ALERT_COOLDOWN: int = int(os.getenv("ALERT_COOLDOWN", 300))  # 5 minutes
    EMAIL_ALERTS_ENABLED: bool = os.getenv("EMAIL_ALERTS_ENABLED", "False").lower() == "true"

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

settings = Settings()