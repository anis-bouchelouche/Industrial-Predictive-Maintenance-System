"""
Edge computing simulation for local preprocessing and inference
"""

import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from collections import deque

logger = logging.getLogger(__name__)

class EdgeNode:
    def __init__(self, node_id: str, buffer_size: int = 100):
        self.node_id = node_id
        self.buffer_size = buffer_size
        # Rolling buffers for each sensor type
        self.temperature_buffer = deque(maxlen=buffer_size)
        self.vibration_buffer = deque(maxlen=buffer_size)
        self.pressure_buffer = deque(maxlen=buffer_size)
        self.current_buffer = deque(maxlen=buffer_size)
        self.voltage_buffer = deque(maxlen=buffer_size)
        self.timestamp_buffer = deque(maxlen=buffer_size)

        # Local models (simplified versions for edge)
        self.local_thresholds = {
            'vibration_warning': 5.0,
            'vibration_critical': 8.0,
            'temperature_warning': 60.0,
            'temperature_critical': 80.0,
            'pressure_deviation': 0.3  # 30% deviation from baseline
        }

        # Baseline values (would be learned during setup)
        self.baselines = {
            'temperature': 45.0,
            'vibration': 2.5,
            'pressure': 150.0,
            'current': 10.0,
            'voltage': 415.0
        }

        # Local alert history
        self.local_alerts = []

    def ingest_sensor_data(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Ingest sensor data and perform local edge processing"""
        timestamp = sensor_data.get('timestamp', datetime.now())

        # Add to buffers
        self.temperature_buffer.append(sensor_data.get('temperature', 0))
        self.vibration_buffer.append(sensor_data.get('vibration', 0))
        self.pressure_buffer.append(sensor_data.get('pressure', 0))
        self.current_buffer.append(sensor_data.get('current', 0))
        self.voltage_buffer.append(sensor_data.get('voltage', 0))
        self.timestamp_buffer.append(timestamp)

        # Perform local analysis
        results = self._perform_local_analysis()

        # Determine if we should send data to cloud
        should_send_to_cloud = self._should_transmit_to_cloud(results)

        return {
            "node_id": self.node_id,
            "timestamp": timestamp,
            "local_analysis": results,
            "should_transmit": should_send_to_cloud,
            "buffer_levels": {
                "temperature": len(self.temperature_buffer),
                "vibration": len(self.vibration_buffer),
                "pressure": len(self.pressure_buffer)
            }
        }

    def _perform_local_analysis(self) -> Dict[str, Any]:
        """Perform local edge analysis for immediate fault detection"""
        if len(self.vibration_buffer) < 5:
            return {"status": "insufficient_data", "alerts": []}

        alerts = []
        status = "normal"

        # Calculate recent statistics
        recent_vib = list(self.vibration_buffer)[-5:]
        recent_temp = list(self.temperature_buffer)[-5:]
        recent_press = list(self.pressure_buffer)[-5:]

        vib_mean = np.mean(recent_vib)
        vib_std = np.std(recent_vib)
        temp_mean = np.mean(recent_temp)
        press_mean = np.mean(recent_press)

        # Check for immediate threats
        if vib_mean > self.local_thresholds['vibration_critical']:
            alerts.append({
                "type": "vibration_critical",
                "severity": "critical",
                "message": f"Critical vibration level: {vib_mean:.2f} mm/s",
                "value": vib_mean,
                "threshold": self.local_thresholds['vibration_critical']
            })
            status = "critical"
        elif vib_mean > self.local_thresholds['vibration_warning']:
            alerts.append({
                "type": "vibration_warning",
                "severity": "warning",
                "message": f"High vibration level: {vib_mean:.2f} mm/s",
                "value": vib_mean,
                "threshold": self.local_thresholds['vibration_warning']
            })
            if status == "normal":
                status = "warning"

        if temp_mean > self.local_thresholds['temperature_critical']:
            alerts.append({
                "type": "temperature_critical",
                "severity": "critical",
                "message": f"Critical temperature: {temp_mean:.1f}°C",
                "value": temp_mean,
                "threshold": self.local_thresholds['temperature_critical']
            })
            status = "critical"
        elif temp_mean > self.local_thresholds['temperature_warning']:
            alerts.append({
                "type": "temperature_warning",
                "severity": "warning",
                "message": f"High temperature: {temp_mean:.1f}°C",
                "value": temp_mean,
                "threshold": self.local_thresholds['temperature_warning']
            })
            if status == "normal":
                status = "warning"

        # Check for pressure anomalies (sudden changes)
        if len(self.pressure_buffer) >= 10:
            press_recent = list(self.pressure_buffer)[-5:]
            press_older = list(self.pressure_buffer)[-10:-5]
            press_change = abs(np.mean(press_recent) - np.mean(press_older)) / np.mean(press_older) if np.mean(press_older) > 0 else 0

            if press_change > self.local_thresholds['pressure_deviation']:
                alerts.append({
                    "type": "pressure_anomaly",
                    "severity": "warning",
                    "message": f"Pressure deviation detected: {press_change*100:.1f}%",
                    "value": press_change,
                    "threshold": self.local_thresholds['pressure_deviation']
                })
                if status == "normal":
                    status = "warning"

        # Store alerts locally
        for alert in alerts:
            alert['timestamp'] = datetime.now()
            self.local_alerts.append(alert)

        # Keep only recent alerts
        if len(self.local_alerts) > 100:
            self.local_alerts = self.local_alerts[-100:]

        return {
            "status": status,
            "alerts": alerts,
            "local_statistics": {
                "vibration_mean": vib_mean,
                "vibration_std": vib_std,
                "temperature_mean": temp_mean,
                "pressure_mean": press_mean
            }
        }

    def _should_transmit_to_cloud(self, local_results: Dict[str, Any]) -> bool:
        """Determine if data should be transmitted to cloud for further analysis"""
        # Always transmit if there are alerts
        if local_results.get("alerts"):
            return True

        # Transmit periodically for model updates (every 50 readings)
        if len(self.temperature_buffer) % 50 == 0:
            return True

        # Transmit if statistical characteristics have changed significantly
        if len(self.temperature_buffer) >= 20:
            recent_temp = list(self.temperature_buffer)[-10:]
            older_temp = list(self.temperature_buffer)[-20:-10]

            if len(recent_temp) > 0 and len(older_temp) > 0:
                temp_shift = abs(np.mean(recent_temp) - np.mean(older_temp))
                if temp_shift > 2.0:  # Significant temperature shift
                    return True

        # Default: transmit every 10 readings to balance bandwidth and timeliness
        return len(self.temperature_buffer) % 10 == 0

    def get_local_buffer_data(self) -> Dict[str, List[float]]:
        """Get current buffer data for transmission to cloud"""
        return {
            "temperature": list(self.temperature_buffer),
            "vibration": list(self.vibration_buffer),
            "pressure": list(self.pressure_buffer),
            "current": list(self.current_buffer),
            "voltage": list(self.voltage_buffer),
            "timestamps": [ts.isoformat() if hasattr(ts, 'isoformat') else str(ts)
                         for ts in self.timestamp_buffer]
        }

    def clear_buffers(self):
        """Clear buffers after transmission"""
        self.temperature_buffer.clear()
        self.vibration_buffer.clear()
        self.pressure_buffer.clear()
        self.current_buffer.clear()
        self.voltage_buffer.clear()
        self.timestamp_buffer.clear()

class EdgeComputingManager:
    def __init__(self):
        self.edge_nodes = {}

    def register_edge_node(self, node_id: str, buffer_size: int = 100) -> EdgeNode:
        """Register a new edge node"""
        node = EdgeNode(node_id, buffer_size)
        self.edge_nodes[node_id] = node
        logger.info(f"Registered edge node: {node_id}")
        return node

    def get_edge_node(self, node_id: str) -> Optional[EdgeNode]:
        """Get an edge node by ID"""
        return self.edge_nodes.get(node_id)

    def process_sensor_data(self, node_id: str, sensor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process sensor data through the appropriate edge node"""
        if node_id not in self.edge_nodes:
            self.register_edge_node(node_id)

        node = self.edge_nodes[node_id]
        return node.ingest_sensor_data(sensor_data)

# Global edge computing manager
edge_manager = EdgeComputingManager()