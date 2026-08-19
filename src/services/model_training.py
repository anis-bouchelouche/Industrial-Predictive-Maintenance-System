"""
Machine learning model training and prediction service
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import joblib
import os
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from src.core.database import SessionLocal
from src.models.equipment import Equipment, SensorData, Prediction
from src.core.config import settings
import logging
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam

logger = logging.getLogger(__name__)

class PredictiveMaintenanceModel:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.model_path = settings.MODEL_PATH
        os.makedirs(self.model_path, exist_ok=True)

        # Initialize models
        self._initialize_models()

    def _initialize_models(self):
        """Initialize or load existing models"""
        try:
            # Load Random Forest model
            rf_path = os.path.join(self.model_path, "random_forest_model.joblib")
            if os.path.exists(rf_path):
                self.models['random_forest'] = joblib.load(rf_path)
                self.scalers['random_forest'] = joblib.load(
                    os.path.join(self.model_path, "rf_scaler.joblib")
                )
            else:
                self.models['random_forest'] = RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42
                )
                self.scalers['random_forest'] = StandardScaler()

            # Load Gradient Boosting model
            gb_path = os.path.join(self.model_path, "gradient_boosting_model.joblib")
            if os.path.exists(gb_path):
                self.models['gradient_boosting'] = joblib.load(gb_path)
                self.scalers['gradient_boosting'] = joblib.load(
                    os.path.join(self.model_path, "gb_scaler.joblib")
                )
            else:
                self.models['gradient_boosting'] = GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=6,
                    random_state=42
                )
                self.scalers['gradient_boosting'] = StandardScaler()

            # Load LSTM model
            lstm_path = os.path.join(self.model_path, "lstm_model.h5")
            scaler_lstm_path = os.path.join(self.model_path, "lstm_scaler.joblib")
            if os.path.exists(lstm_path) and os.path.exists(scaler_lstm_path):
                self.models['lstm'] = tf.keras.models.load_model(lstm_path)
                self.scalers['lstm'] = joblib.load(scaler_lstm_path)
            else:
                # LSTM model will be created during training
                pass

            logger.info("Models initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing models: {e}")

    def extract_features(self, sensor_data: List[SensorData]) -> np.ndarray:
        """Extract features from sensor data for ML models"""
        if len(settings.SEQUENCE_LENGTH) > len(sensor_data):
            # Pad with zeros if not enough data
            padded_data = list(sensor_data) + [sensor_data[-1]] * (settings.SEQUENCE_LENGTH - len(sensor_data))
        else:
            padded_data = sensor_data[-settings.SEQUENCE_LENGTH:]

        # Extract sensor readings
        temperatures = [d.temperature for d in padded_data]
        vibrations = [d.vibration for d in padded_data]
        pressures = [d.pressure for d in padded_data]
        currents = [d.current for d in padded_data]
        voltages = [d.voltage for d in padded_data]

        # Statistical features
        features = []
        for signal in [temperatures, vibrations, pressures, currents, voltages]:
            features.extend([
                np.mean(signal),
                np.std(signal),
                np.min(signal),
                np.max(signal),
                np.percentile(signal, 25),
                np.percentile(signal, 75),
                np.median(signal),
                # Add some frequency domain features (simplified)
                np.fft.fft(signal)[1:3].real.mean() if len(signal) > 2 else 0,
                np.fft.fft(signal)[1:3].imag.mean() if len(signal) > 2 else 0
            ])

        return np.array(features).reshape(1, -1)

    def prepare_lstm_sequence(self, sensor_data: List[SensorData]) -> np.ndarray:
        """Prepare sequence data for LSTM model"""
        if len(sensor_data) < settings.SEQUENCE_LENGTH:
            # Pad with zeros or repeat last values
            padding_needed = settings.SEQUENCE_LENGTH - len(sensor_data)
            padded_data = list(sensor_data) + [sensor_data[-1]] * padding_needed if sensor_data else [
                SensorData(temperature=0, vibration=0, pressure=0, current=0, voltage=0)
            ] * settings.SEQUENCE_LENGTH
        else:
            padded_data = sensor_data[-settings.SEQUENCE_LENGTH:]

        # Extract sensor values
        sequence = []
        for data in padded_data:
            sequence.append([
                data.temperature,
                data.vibration,
                data.pressure,
                data.current,
                data.voltage
            ])

        sequence = np.array(sequence)
        # Scale the sequence
        if 'lstm' in self.scalers:
            sequence = self.scalers['lstm'].transform(sequence.reshape(-1, sequence.shape[-1])).reshape(sequence.shape)
        return sequence.reshape(1, sequence.shape[0], sequence.shape[1])

    def train_models(self, equipment_id: int = None):
        """Train models with historical data"""
        logger.info("Starting model training...")

        db = SessionLocal()
        try:
            # Get training data
            query = db.query(SensorData)
            if equipment_id:
                query = query.filter(SensorData.equipment_id == equipment_id)

            # Get sensor data from last 30 days
            cutoff_date = datetime.now() - timedelta(days=30)
            sensor_data = query.filter(SensorData.timestamp >= cutoff_date).all()

            if len(sensor_data) < 100:
                logger.warning("Insufficient data for training. Generating synthetic data.")
                sensor_data = self._generate_training_data(db, equipment_id)

            # Group by equipment
            equipment_groups = {}
            for data in sensor_data:
                if data.equipment_id not in equipment_groups:
                    equipment_groups[data.equipment_id] = []
                equipment_groups[data.equipment_id].append(data)

            # Prepare training datasets
            X_rf = []
            y_rf = []
            X_lstm = []
            y_lstm = []

            for eq_id, data_list in equipment_groups.items():
                # Sort by timestamp
                data_list.sort(key=lambda x: x.timestamp)

                # Create labels (simplified: failure if vibration > threshold in next 24h)
                for i in range(len(data_list) - 10):  # Leave room for lookahead
                    current_data = data_list[i]
                    future_data = data_list[i+1:i+11]  # Next 10 readings

                    # Label: 1 if any future vibration exceeds threshold
                    label = 1 if any(d.vibration > 8.0 for d in future_data) else 0

                    # Features for traditional ML
                    features = self.extract_features(data_list[max(0, i-settings.SEQUENCE_LENGTH+1):i+1])
                    X_rf.append(features.flatten())
                    y_rf.append(label)

                    # Sequence for LSTM
                    if i >= settings.SEQUENCE_LENGTH - 1:
                        sequence = self.prepare_lstm_sequence(
                            data_list[max(0, i-settings.SEQUENCE_LENGTH+1):i+1]
                        )
                        X_lstm.append(sequence)
                        y_lstm.append(label)

            if len(X_rf) == 0:
                logger.warning("No training data prepared. Using synthetic data.")
                X_rf, y_rf, X_lstm, y_lstm = self._generate_synthetic_training_data()

            X_rf = np.array(X_rf)
            y_rf = np.array(y_rf)
            X_lstm = np.array(X_lstm) if len(X_lstm) > 0 else np.array([])
            y_lstm = np.array(y_lstm) if len(y_lstm) > 0 else np.array([])

            # Train Random Forest
            logger.info("Training Random Forest model...")
            X_rf_train, X_rf_test, y_rf_train, y_rf_test = train_test_split(
                X_rf, y_rf, test_size=0.2, random_state=42
            )

            X_rf_train_scaled = self.scalers['random_forest'].fit_transform(X_rf_train)
            X_rf_test_scaled = self.scalers['random_forest'].transform(X_rf_test)

            self.models['random_forest'].fit(X_rf_train_scaled, y_rf_train)

            # Evaluate RF
            y_rf_pred = self.models['random_forest'].predict(X_rf_test_scaled)
            rf_auc = roc_auc_score(y_rf_test, y_rf_pred) if len(set(y_rf_test)) > 1 else 0.5
            logger.info(f"Random Forest AUC: {rf_auc:.3f}")

            # Save RF model
            joblib.dump(self.models['random_forest'],
                       os.path.join(self.model_path, "random_forest_model.joblib"))
            joblib.dump(self.scalers['random_forest'],
                       os.path.join(self.model_path, "rf_scaler.joblib"))

            # Train Gradient Boosting
            logger.info("Training Gradient Boosting model...")
            X_gb_train, X_gb_test, y_gb_train, y_gb_test = train_test_split(
                X_rf, y_rf, test_size=0.2, random_state=42
            )

            X_gb_train_scaled = self.scalers['gradient_boosting'].fit_transform(X_gb_train)
            X_gb_test_scaled = self.scalers['gradient_boosting'].transform(X_gb_test)

            self.models['gradient_boosting'].fit(X_gb_train_scaled, y_gb_train)

            # Save GB model
            joblib.dump(self.models['gradient_boosting'],
                       os.path.join(self.model_path, "gradient_boosting_model.joblib"))
            joblib.dump(self.scalers['gradient_boosting'],
                       os.path.join(self.model_path, "gb_scaler.joblib"))

            # Train LSTM if we have enough sequence data
            if len(X_lstm) > 50:
                logger.info("Training LSTM model...")
                self._train_lstm_model(X_lstm, y_lstm)

            logger.info("Model training completed successfully")

        except Exception as e:
            logger.error(f"Error during model training: {e}")
            raise
        finally:
            db.close()

    def _train_lstm_model(self, X_lstm: np.ndarray, y_lstm: np.ndarray):
        """Train LSTM model"""
        try:
            # Split data
            split_idx = int(0.8 * len(X_lstm))
            X_train, X_val = X_lstm[:split_idx], X_lstm[split_idx:]
            y_train, y_val = y_lstm[:split_idx], y_lstm[split_idx:]

            # Build LSTM model
            model = Sequential([
                LSTM(50, return_sequences=True, input_shape=(X_lstm.shape[1], X_lstm.shape[2])),
                Dropout(0.2),
                LSTM(50, return_sequences=False),
                Dropout(0.2),
                Dense(25),
                Dense(1, activation='sigmoid')
            ])

            model.compile(optimizer=Adam(learning_rate=0.001),
                         loss='binary_crossentropy',
                         metrics=['accuracy'])

            # Train model
            history = model.fit(
                X_train, y_train,
                batch_size=32,
                epochs=20,
                validation_data=(X_val, y_val),
                verbose=1
            )

            # Save model
            model.save(os.path.join(self.model_path, "lstm_model.h5"))
            # Note: LSTM scaler is already saved during initialization

            self.models['lstm'] = model
            logger.info("LSTM model trained and saved")

        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")

    def predict_failure(self, equipment_id: int) -> Dict:
        """Predict failure probability for equipment"""
        db = SessionLocal()
        try:
            # Get recent sensor data
            cutoff_time = datetime.now() - timedelta(minutes=settings.SEQUENCE_LENGTH * 2)
            sensor_data = db.query(SensorData).filter(
                SensorData.equipment_id == equipment_id,
                SensorData.timestamp >= cutoff_time
            ).order_by(SensorData.timestamp.desc()).limit(settings.SEQUENCE_LENGTH).all()

            if len(sensor_data) < 10:
                # Not enough data
                return {
                    "equipment_id": equipment_id,
                    "failure_probability": 0.1,
                    "prediction_time": datetime.now(),
                    "model_used": "insufficient_data"
                }

            # Get predictions from all models
            predictions = {}

            # Random Forest prediction
            rf_features = self.extract_features(list(reversed(sensor_data)))
            rf_features_scaled = self.scalers['random_forest'].transform(rf_features)
            rf_prob = self.models['random_forest'].predict_proba(rf_features_scaled)[0][1]
            predictions['random_forest'] = float(rf_prob)

            # Gradient Boosting prediction
            gb_features_scaled = self.scalers['gradient_boosting'].transform(rf_features)
            gb_prob = self.models['gradient_boosting'].predict_proba(gb_features_scaled)[0][1]
            predictions['gradient_boosting'] = float(gb_prob)

            # LSTM prediction (if available)
            if 'lstm' in self.models and len(sensor_data) >= settings.SEQUENCE_LENGTH:
                lstm_sequence = self.prepare_lstm_sequence(list(reversed(sensor_data)))
                lstm_prob = float(self.models['lstm'].predict(lstm_sequence)[0][0])
                predictions['lstm'] = lstm_prob

            # Ensemble prediction (weighted average)
            weights = {'random_forest': 0.3, 'gradient_boosting': 0.3, 'lstm': 0.4}
            total_weight = 0
            weighted_sum = 0

            for model_name, prob in predictions.items():
                if model_name in weights:
                    weighted_sum += prob * weights[model_name]
                    total_weight += weights[model_name]

            if total_weight > 0:
                final_probability = weighted_sum / total_weight
            else:
                final_probability = 0.1

            # Estimate time to failure (simplified)
            predicted_failure_time = None
            if final_probability > settings.PREDICTION_THRESHOLD:
                # Simple estimation: higher probability = sooner failure
                hours_to_failure = max(1, (1 - final_probability) * 720)  # Up to 30 days
                predicted_failure_time = datetime.now() + timedelta(hours=hours_to_failure)

            # Save prediction to database
            prediction_record = Prediction(
                equipment_id=equipment_id,
                failure_probability=final_probability,
                predicted_failure_time=predicted_failure_time,
                model_version="1.0",
                features_used=str(list(predictions.keys()))
            )
            db.add(prediction_record)
            db.commit()

            return {
                "equipment_id": equipment_id,
                "failure_probability": float(final_probability),
                "prediction_time": datetime.now(),
                "predicted_failure_time": predicted_failure_time,
                "model_used": "ensemble",
                "individual_predictions": predictions
            }

        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return {
                "equipment_id": equipment_id,
                "failure_probability": 0.0,
                "error": str(e)
            }
        finally:
            db.close()

    def _generate_training_data(self, db: Session, equipment_id: int = None) -> List:
        """Generate synthetic training data for demonstration"""
        return self._generate_synthetic_training_data()[0:4]  # Return just the X parts

    def _generate_synthetic_training_data(self) -> Tuple:
        """Generate completely synthetic data for when no real data is available"""
        logger.info("Generating synthetic training data")

        # Generate synthetic feature data
        np.random.seed(42)
        n_samples = 1000
        n_features = 45  # 5 sensors * 9 features each

        # Normal operation data
        X_normal = np.random.normal(0, 1, (n_samples//2, n_features))
        y_normal = np.zeros(n_samples//2)

        # Fault condition data (shifted mean and higher variance)
        X_fault = np.random.normal(0.5, 1.5, (n_samples//2, n_features))
        y_fault = np.ones(n_samples//2)

        X_rf = np.vstack([X_normal, X_fault])
        y_rf = np.hstack([y_normal, y_fault])

        # Shuffle
        indices = np.random.permutation(len(X_rf))
        X_rf = X_rf[indices]
        y_rf = y_rf[indices]

        # Generate LSTM sequence data (3D: samples, timesteps, features)
        n_lstm_samples = 500
        X_lstm_normal = np.random.normal(0, 1, (n_lstm_samples//2, settings.SEQUENCE_LENGTH, 5))
        X_lstm_fault = np.random.normal(0.3, 1.2, (n_lstm_samples//2, settings.SEQUENCE_LENGTH, 5))
        X_lstm = np.vstack([X_lstm_normal, X_lstm_fault])
        y_lstm = np.hstack([np.zeros(n_lstm_samples//2), np.ones(n_lstm_samples//2)])

        # Shuffle LSTM data
        lstm_indices = np.random.permutation(len(X_lstm))
        X_lstm = X_lstm[lstm_indices]
        y_lstm = y_lstm[lstm_indices]

        return X_rf, y_rf, X_lstm, y_lstm

# Global model instance
model_service = PredictiveMaintenanceModel()

async def initialize_models():
    """Initialize models (called from main app)"""
    # Models are initialized in constructor
    # Optionally train if no existing models
    model_path = settings.MODEL_PATH
    rf_path = os.path.join(model_path, "random_forest_model.joblib")
    if not os.path.exists(rf_path):
        logger.info("No existing models found. Training initial models...")
        model_service.train_models()