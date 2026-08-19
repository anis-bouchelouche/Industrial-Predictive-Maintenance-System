"""
Model explainability service using SHAP values
"""

import numpy as np
import shap
import joblib
import os
from typing import Dict, List, Any
from src.core.config import settings
import logging

logger = logging.getLogger(__name__)

class ModelExplainer:
    def __init__(self):
        self.explainers = {}
        self.feature_names = [
            'temp_mean', 'temp_std', 'temp_min', 'temp_max', 'temp_25p', 'temp_75p', 'temp_median', 'temp_fft_real', 'temp_fft_imag',
            'vib_mean', 'vib_std', 'vib_min', 'vib_max', 'vib_25p', 'vib_75p', 'vib_median', 'vib_fft_real', 'vib_fft_imag',
            'press_mean', 'press_std', 'press_min', 'press_max', 'press_25p', 'press_75p', 'press_median', 'press_fft_real', 'press_fft_imag',
            'curr_mean', 'curr_std', 'curr_min', 'curr_max', 'curr_25p', 'curr_75p', 'curr_median', 'curr_fft_real', 'curr_fft_imag',
            'volt_mean', 'volt_std', 'volt_min', 'volt_max', 'volt_25p', 'volt_75p', 'volt_median', 'volt_fft_real', 'volt_fft_imag'
        ]
        self._initialize_explainers()

    def _initialize_explainers(self):
        """Initialize SHAP explainers for tree-based models"""
        try:
            # Initialize Random Forest explainer
            rf_model_path = f"{settings.MODEL_PATH}/random_forest_model.joblib"
            rf_scaler_path = f"{settings.MODEL_PATH}/rf_scaler.joblib"

            if (os.path.exists(rf_model_path) and os.path.exists(rf_scaler_path)):
                rf_model = joblib.load(rf_model_path)
                rf_scaler = joblib.load(rf_scaler_path)

                # Create explainer for tree model
                self.explainers['random_forest'] = shap.TreeExplainer(rf_model)
                logger.info("Random Forest SHAP explainer initialized")
            else:
                logger.warning("Random Forest model files not found for explainability")

            # Initialize Gradient Boosting explainer
            gb_model_path = f"{settings.MODEL_PATH}/gradient_boosting_model.joblib"
            gb_scaler_path = f"{settings.MODEL_PATH}/gb_scaler.joblib"

            if (os.path.exists(gb_model_path) and os.path.exists(gb_scaler_path)):
                gb_model = joblib.load(gb_model_path)
                gb_scaler = joblib.load(gb_scaler_path)

                # Create explainer for tree model
                self.explainers['gradient_boosting'] = shap.TreeExplainer(gb_model)
                logger.info("Gradient Boosting SHAP explainer initialized")
            else:
                logger.warning("Gradient Boosting model files not found for explainability")

        except Exception as e:
            logger.error(f"Error initializing explainers: {e}")

    def explain_prediction(self, features: np.ndarray, model_type: str = 'random_forest') -> Dict[str, Any]:
        """Generate SHAP explanation for a prediction"""
        if model_type not in self.explainers:
            return {"error": f"Explainer for {model_type} not available"}

        try:
            explainer = self.explainers[model_type]

            # Calculate SHAP values
            shap_values = explainer.shap_values(features)

            # For binary classification, shap_values is a list [class0_values, class1_values]
            if isinstance(shap_values, list):
                # We want explanation for the positive class (failure)
                shap_values = shap_values[1]

            # Create feature importance dictionary
            feature_importance = {}
            for i, name in enumerate(self.feature_names):
                if i < len(shap_values[0]):
                    feature_importance[name] = float(shap_values[0][i])

            # Sort by absolute importance
            sorted_importance = dict(sorted(feature_importance.items(),
                                          key=lambda x: abs(x[1]), reverse=True))

            return {
                "model_type": model_type,
                "feature_importance": sorted_importance,
                "top_5_features": dict(list(sorted_importance.items())[:5]),
                "expected_value": float(explainer.expected_value[1] if isinstance(explainer.expected_value, list) else explainer.expected_value)
            }

        except Exception as e:
            logger.error(f"Error generating explanation: {e}")
            return {"error": str(e)}

# Global explainer instance
explainer = ModelExplainer()