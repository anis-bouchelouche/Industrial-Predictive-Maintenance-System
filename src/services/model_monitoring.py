"""
Model performance monitoring service for detecting concept drift and triggering retraining
"""

import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import logging
from collections import deque
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

logger = logging.getLogger(__name__)

class ModelPerformanceMonitor:
    def __init__(self, window_size: int = 100, drift_threshold: float = 0.05):
        self.window_size = window_size
        self.drift_threshold = drift_threshold

        # Performance metrics tracking
        self.prediction_history = deque(maxlen=window_size)
        self.actual_outcomes = deque(maxlen=window_size)  # Would come from maintenance logs
        self.performance_metrics = {
            'accuracy': deque(maxlen=50),
            'precision': deque(maxlen=50),
            'recall': deque(maxlen=50),
            'f1_score': deque(maxlen=50),
            'auc_roc': deque(maxlen=50)
        }

        # drift detection
        self.baseline_performance = None
        self.performance_trend = []

        # Alert thresholds
        self.alert_thresholds = {
            'accuracy_drop': 0.1,  # 10% drop triggers warning
            'precision_drop': 0.15,
            'recall_drop': 0.15
        }

    def add_prediction(self, equipment_id: int, prediction_prob: float,
                      predicted_at: datetime, actual_failure: Optional[bool] = None):
        """Add a prediction to the monitoring window"""
        prediction_record = {
            'equipment_id': equipment_id,
            'prediction_probability': prediction_prob,
            'predicted_at': predicted_at,
            'actual_failure': actual_failure,  # None if not yet known
            'processed_at': datetime.now()
        }

        self.prediction_history.append(prediction_record)

        # If we have the actual outcome, update performance metrics
        if actual_failure is not None:
            self.actual_outcomes.append({
                'equipment_id': equipment_id,
                'actual_failure': actual_failure,
                'predicted_at': predicted_at
            })
            self._update_performance_metrics()

    def _update_performance_metrics(self):
        """Update performance metrics based on recent predictions with known outcomes"""
        # Get recent predictions with known outcomes
        recent_predictions = []
        recent_actuals = []

        for pred, actual in zip(self.prediction_history, self.actual_outcomes):
            if pred['actual_failure'] is not None and actual['actual_failure'] is not None:
                recent_predictions.append(pred['prediction_probability'])
                recent_actuals.append(actual['actual_failure'])

        if len(recent_predictions) < 10:  # Need minimum samples
            return

        # Convert probabilities to binary predictions (threshold at 0.5)
        binary_predictions = [1 if p >= 0.5 else 0 for p in recent_predictions]

        try:
            # Calculate metrics
            accuracy = accuracy_score(recent_actuals, binary_predictions)
            precision = precision_score(recent_actuals, binary_predictions, zero_division=0)
            recall = recall_score(recent_actuals, binary_predictions, zero_division=0)
            f1 = f1_score(recent_actuals, binary_predictions, zero_division=0)

            # For AUC, we need the probabilities
            if len(set(recent_actuals)) > 1:  # Need both classes
                auc_roc = roc_auc_score(recent_actuals, recent_predictions)
            else:
                auc_roc = 0.5  # No discrimination ability

            # Store metrics
            self.performance_metrics['accuracy'].append(accuracy)
            self.performance_metrics['precision'].append(precision)
            self.performance_metrics['recall'].append(recall)
            self.performance_metrics['f1_score'].append(f1)
            self.performance_metrics['auc_roc'].append(auc_roc)

            # Check for drift
            self._check_for_drift()

        except Exception as e:
            logger.error(f"Error updating performance metrics: {e}")

    def _check_for_drift(self):
        """Check for performance degradation that might indicate concept drift"""
        if len(self.performance_metrics['accuracy']) < 10:
            return

        # Calculate recent average performance
        recent_accuracy = np.mean(list(self.performance_metrics['accuracy'])[-5:])
        recent_precision = np.mean(list(self.performance_metrics['precision'])[-5:])
        recent_recall = np.mean(list(self.performance_metrics['recall'])[-5:])

        # Establish baseline if not set
        if self.baseline_performance is None:
            self.baseline_performance = {
                'accuracy': np.mean(list(self.performance_metrics['accuracy'])),
                'precision': np.mean(list(self.performance_metrics['precision'])),
                'recall': np.mean(list(self.performance_metrics['recall']))
            }
            return

        # Check for significant drops
        accuracy_drop = self.baseline_performance['accuracy'] - recent_accuracy
        precision_drop = self.baseline_performance['precision'] - recent_precision
        recall_drop = self.baseline_performance['recall'] - recent_recall

        alerts = []
        if accuracy_drop > self.alert_thresholds['accuracy_drop']:
            alerts.append({
                'type': 'accuracy_drift',
                'severity': 'warning' if accuracy_drop < 0.2 else 'critical',
                'message': f'Accuracy dropped by {accuracy_drop:.3f}',
                'value': accuracy_drop,
                'threshold': self.alert_thresholds['accuracy_drop']
            })

        if precision_drop > self.alert_thresholds['precision_drop']:
            alerts.append({
                'type': 'precision_drift',
                'severity': 'warning' if precision_drop < 0.2 else 'critical',
                'message': f'Precision dropped by {precision_drop:.3f}',
                'value': precision_drop,
                'threshold': self.alert_thresholds['precision_drop']
            })

        if recall_drop > self.alert_thresholds['recall_drop']:
            alerts.append({
                'type': 'recall_drift',
                'severity': 'warning' if recall_drop < 0.2 else 'critical',
                'message': f'Recall dropped by {recall_drop:.3f}',
                'value': recall_drop,
                'threshold': self.alert_thresholds['recall_drop']
            })

        # Log alerts
        for alert in alerts:
            logger.warning(f"Model drift detected: {alert['message']}")

        # Store trend data
        self.performance_trend.append({
            'timestamp': datetime.now(),
            'accuracy': recent_accuracy,
            'precision': recent_precision,
            'recall': recent_recall,
            'alerts': alerts
        })

        # Keep trend history manageable
        if len(self.performance_trend) > 1000:
            self.performance_trend = self.performance_trend[-1000:]

    def get_performance_report(self) -> Dict[str, Any]:
        """Get current performance monitoring report"""
        if len(self.performance_metrics['accuracy']) == 0:
            return {
                'status': 'insufficient_data',
                'message': 'Not enough predictions with known outcomes to calculate performance'
            }

        current_metrics = {}
        for metric_name, metric_values in self.performance_metrics.items():
            if len(metric_values) > 0:
                current_metrics[metric_name] = {
                    'current': float(np.mean(list(metric_values)[-10:])) if len(metric_values) >= 10 else float(np.mean(list(metric_values))),
                    'trend': 'stable',  # Simplified - could calculate slope
                    'samples': len(metric_values)
                }

        # Determine if retraining is recommended
        retraining_recommended = False
        retraining_reasons = []

        if self.baseline_performance is not None and len(self.performance_metrics['accuracy']) >= 10:
            recent_acc = np.mean(list(self.performance_metrics['accuracy'])[-5:])
            baseline_acc = self.baseline_performance['accuracy']

            if (baseline_acc - recent_acc) > self.alert_thresholds['accuracy_drop']:
                retraining_recommended = True
                retraining_reasons.append(f"Accuracy dropped by {baseline_acc - recent_acc:.3f}")

        return {
            'status': 'monitoring_active',
            'current_metrics': current_metrics,
            'baseline_performance': self.baseline_performance,
            'retraining_recommended': retraining_recommended,
            'retraining_reasons': retraining_reasons,
            'total_predictions_tracked': len(self.prediction_history),
            'predictions_with_outcomes': len([p for p in self.prediction_history if p['actual_failure'] is not None]),
            'monitoring_window_size': self.window_size,
            'last_updated': datetime.now().isoformat()
        }

    def should_trigger_retraining(self) -> bool:
        """Determine if model retraining should be triggered"""
        report = self.get_performance_report()
        return report.get('retraining_recommended', False)

# Global monitor instance
model_monitor = ModelPerformanceMonitor()