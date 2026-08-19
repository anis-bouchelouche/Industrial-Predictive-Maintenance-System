"""
Root cause analysis service for fault diagnosis using frequency domain analysis
"""

import numpy as np
from typing import Dict, List, Any, Tuple
from scipy import signal
from scipy.fft import fft, fftfreq
import logging

logger = logging.getLogger(__name__)

class RootCauseAnalyzer:
    def __init__(self, sampling_rate: float = 10.0):  # 10 Hz default sampling rate
        self.sampling_rate = sampling_rate
        self.nyquist = sampling_rate / 2

        # Fault frequency signatures (in Hz) for common industrial equipment faults
        # These would be calibrated for specific equipment types in practice
        self.fault_signatures = {
            'bearing_fault': {
                'name': 'Bearing Fault',
                'freq_ranges': [(0, 50), (100, 200)],  # Example ranges
                'description': 'Typically shows energy in specific frequency bands related to bearing geometry',
                'severity_indicator': 'high_frequency_energy'
            },
            'misalignment': {
                'name': 'Misalignment',
                'freq_ranges': [(1, 5), (10, 20)],  # 1x and 2x RPM frequencies
                'description': 'Shows elevated energy at 1x and 2x rotation frequencies',
                'severity_indicator': 'sync_energy'
            },
            'imbalance': {
                'name': 'Imbalance',
                'freq_ranges': [(0.8, 1.2)],  # 1x RPM frequency
                'description': 'Strong signal at 1x rotation frequency',
                'severity_indicator': 'sync_energy'
            },
            'looseness': {
                'name': 'Looseness',
                'freq_ranges': [(0, 0.5 * sampling_rate)],  # Broadband
                'description': 'Broadband energy increase, often with harmonics',
                'severity_indicator': 'broadband_energy'
            },
            'electrical_fault': {
                'name': 'Electrical Fault (Motor)',
                'freq_ranges': [(2 * 60, 2 * 60), (4 * 60, 4 * 60)],  # 2x and 4x line frequency for 60Hz power
                'description': 'Energy at multiples of line frequency',
                'severity_indicator': 'line_frequency_energy'
            }
        }

    def analyze_vibration_spectrum(self, vibration_data: List[float],
                                 timestamp: float = None) -> Dict[str, Any]:
        """Perform FFT analysis on vibration data to identify potential faults"""
        if len(vibration_data) < 8:
            return {"error": "Insufficient data for FFT analysis"}

        # Convert to numpy array
        signal_data = np.array(vibration_data)

        # Remove mean to focus on AC component
        signal_data = signal_data - np.mean(signal_data)

        # Apply window to reduce spectral leakage
        windowed_data = signal_data * signal.windows.hann(len(signal_data))

        # Compute FFT
        n = len(windowed_data)
        yf = fft(windowed_data)
        xf = fftfreq(n, 1/self.sampling_rate)[:n//2]
        magnitude = 2.0/n * np.abs(yf[0:n//2])

        # Find peak frequencies
        peaks, properties = signal.find_peaks(magnitude, height=np.max(magnitude)*0.1, distance=5)

        # Analyze frequency content for fault signatures
        fault_analysis = self._analyze_fault_signatures(xf, magnitude, peaks)

        # Calculate overall vibration metrics
        rms_vibration = np.sqrt(np.mean(signal_data**2))
        crest_factor = np.max(np.abs(signal_data)) / rms_vibration if rms_vibration > 0 else 0

        return {
            "timestamp": timestamp,
            "frequency_spectrum": {
                "frequencies": xf.tolist(),
                "magnitude": magnitude.tolist()
            },
            "peak_frequencies": xf[peaks].tolist() if len(peaks) > 0 else [],
            "peak_magnitudes": magnitude[peaks].tolist() if len(peaks) > 0 else [],
            "fault_analysis": fault_analysis,
            "vibration_metrics": {
                "rms": float(rms_vibration),
                "crest_factor": float(crest_factor),
                "peak_to_peak": float(np.max(signal_data) - np.min(signal_data))
            },
            "dominant_frequency": float(xf[np.argmax(magnitude)]) if len(magnitude) > 0 else 0.0,
            "spectral_entropy": self._calculate_spectral_entropy(magnitude)
        }

    def _analyze_fault_signatures(self, frequencies: np.ndarray,
                                magnitude: np.ndarray,
                                peaks: np.ndarray) -> Dict[str, Any]:
        """Analyze frequency spectrum for known fault signatures"""
        results = {}

        for fault_key, fault_info in self.fault_signatures.items():
            fault_score = 0.0
            detected_frequencies = []

            # Check each frequency range for this fault type
            for freq_range in fault_info['freq_ranges']:
                low_freq, high_freq = freq_range

                # Find indices within frequency range
                mask = (frequencies >= low_freq) & (frequencies <= high_freq)
                if np.any(mask):
                    # Calculate energy in this band
                    band_energy = np.trapz(magnitude[mask], frequencies[mask])
                    total_energy = np.trapz(magnitude, frequencies)

                    if total_energy > 0:
                        relative_energy = band_energy / total_energy
                        fault_score += relative_energy

                        # Find peak frequencies in this band
                        band_peaks = peaks[(xf := frequencies[peaks]) >= low_freq] & (xf <= high_freq)
                        if len(band_peaks) > 0:
                            detected_frequencies.extend(xf[band_peaks].tolist())

            # Normalize score
            fault_score = min(fault_score, 1.0)

            results[fault_key] = {
                "fault_name": fault_info['name'],
                "description": fault_info['description'],
                "score": float(fault_score),
                "detected_frequencies": list(set(detected_frequencies)),  # Remove duplicates
                "severity": self._score_to_severity(fault_score),
                "likely": fault_score > 0.3
            }

        return results

    def _score_to_severity(self, score: float) -> str:
        """Convert fault score to severity level"""
        if score >= 0.7:
            return "high"
        elif score >= 0.4:
            return "medium"
        elif score >= 0.1:
            return "low"
        else:
            return "minimal"

    def _calculate_spectral_entropy(self, magnitude: np.ndarray) -> float:
        """Calculate spectral entropy as a measure of signal complexity"""
        # Normalize to get probability distribution
        if np.sum(magnitude) == 0:
            return 0.0

        prob = magnitude / np.sum(magnitude)
        # Remove zeros to avoid log(0)
        prob = prob[prob > 0]

        if len(prob) == 0:
            return 0.0

        # Calculate entropy
        entropy = -np.sum(prob * np.log2(prob))
        return float(entropy)

    def generate_fault_report(self, spectrum_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a human-readable fault report from spectrum analysis"""
        if "error" in spectrum_analysis:
            return {"error": spectrum_analysis["error"]}

        fault_analysis = spectrum_analysis.get("fault_analysis", {})
        vibration_metrics = spectrum_analysis.get("vibration_metrics", {})

        # Determine most likely fault
        likely_faults = [
            (key, data) for key, data in fault_analysis.items()
            if data.get("likely", False)
        ]

        likely_faults.sort(key=lambda x: x[1]["score"], reverse=True)

        # Overall assessment
        max_score = max([data["score"] for data in fault_analysis.values()], default=0)
        overall_severity = self._score_to_severity(max_score)

        report = {
            "timestamp": spectrum_analysis.get("timestamp"),
            "overall_assessment": {
                "severity": overall_severity,
                "fault_likelihood": max_score,
                "status": "normal" if overall_severity == "minimal" else
                           "warning" if overall_severity == "low" else
                           "alert" if overall_severity == "medium" else
                           "critical"
            },
            "vibration_metrics": vibration_metrics,
            "spectral_entropy": spectrum_analysis.get("spectral_entropy", 0),
            "likely_faults": [],
            "recommendations": []
        }

        # Add likely faults
        for fault_key, fault_data in likely_faults[:3]:  # Top 3
            report["likely_faults"].append({
                "fault_type": fault_data["fault_name"],
                "confidence": fault_data["score"],
                "description": fault_data["description"],
                "detected_frequencies_hz": fault_data["detected_frequencies"]
            })

        # Generate recommendations
        if overall_severity == "minimal":
            report["recommendations"].append("Continue normal monitoring")
        elif overall_severity == "low":
            report["recommendations"].append("Increase monitoring frequency")
            report["recommendations"].append("Check for basic mechanical issues")
        elif overall_severity == "medium":
            report["recommendations"].append("Schedule maintenance inspection")
            report["recommendations"].append("Check alignment, balance, and bearing condition")
            if any("bearing" in f["fault_type"].lower() for f in report["likely_faults"]):
                report["recommendations"].append("Lubricate bearings and check for wear")
        else:  # high or critical
            report["recommendations"].append("Equipment should be stopped for immediate inspection")
            report["recommendations"].append("Vibrations may indicate imminent failure")
            report["recommendations"].append("Contact maintenance team immediately")

        return report

# Global analyzer instance
root_cause_analyzer = RootCauseAnalyzer()