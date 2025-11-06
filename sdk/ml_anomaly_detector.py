#!/usr/bin/env python3
"""
ML-Based Anomaly Detection Engine
==================================

Machine learning-powered detection system for identifying zero-day threats
and unknown malware variants through behavioral anomaly detection.

Features:
- Behavioral clustering and classification
- Process activity profiling
- File operation pattern analysis
- Network traffic anomaly detection
- Feature extraction from executables
- Ensemble learning for robust detection

Author: Unified Agent Platform Security Team
Date: October 21, 2025
Version: 2.0.0
"""

import numpy as np
import pickle
import hashlib
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass
from collections import defaultdict, deque
from enum import Enum

# Try importing ML libraries (graceful degradation if not installed)
try:
    from sklearn.ensemble import IsolationForest, RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import DBSCAN
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("[ML Detector] scikit-learn not installed. ML features will be limited.")


# ============================================================
# FEATURE EXTRACTION
# ============================================================

@dataclass
class ProcessFeatures:
    """Features extracted from process behavior"""
    pid: int
    name: str
    cpu_percent: float
    memory_mb: float
    io_read_count: int
    io_write_count: int
    network_connections: int
    child_processes: int
    file_operations: int
    registry_operations: int
    timestamp: datetime


@dataclass
class FileFeatures:
    """Features extracted from file analysis"""
    filepath: str
    size_bytes: int
    entropy: float  # Shannon entropy (high = packed/encrypted)
    pe_sections: int
    imports_count: int
    exports_count: int
    suspicious_api_calls: int
    code_to_data_ratio: float
    timestamp: datetime


class MLAnomalyDetector:
    """
    Machine Learning-based Anomaly Detection

    Uses ensemble of algorithms to detect zero-day threats:
    - Isolation Forest: Detects outliers in process behavior
    - Random Forest: Classifies based on trained malware patterns
    - DBSCAN: Clusters similar behaviors
    """

    def __init__(self, models_dir: Optional[Path] = None):
        self.models_dir = models_dir or Path(__file__).parent / "ml_models"
        self.models_dir.mkdir(exist_ok=True)

        # Initialize models
        self.process_anomaly_detector = None
        self.file_classifier = None
        self.behavioral_clusterer = None
        self.scaler = StandardScaler()

        # Training data storage
        self.benign_samples: List[Dict[str, Any]] = []
        self.malicious_samples: List[Dict[str, Any]] = []

        # Historical data for behavioral profiling
        self.process_history: deque = deque(maxlen=10000)
        self.file_history: deque = deque(maxlen=5000)

        # Detection statistics
        self.detections = 0
        self.false_positives = 0
        self.true_positives = 0

        if ML_AVAILABLE:
            self._initialize_models()
        else:
            print("[ML Detector] Running in fallback mode (rule-based only)")

    def _initialize_models(self):
        """Initialize ML models"""
        try:
            # Isolation Forest for anomaly detection
            self.process_anomaly_detector = IsolationForest(
                contamination=0.1,  # Assume 10% of data is anomalous
                random_state=42,
                n_estimators=100
            )

            # Random Forest for classification
            self.file_classifier = RandomForestClassifier(
                n_estimators=200,
                max_depth=20,
                random_state=42
            )

            # DBSCAN for clustering
            self.behavioral_clusterer = DBSCAN(
                eps=0.5,
                min_samples=5
            )

            # Try loading pre-trained models
            self._load_models()

            print("[ML Detector] Models initialized successfully")

        except Exception as e:
            print(f"[ML Detector] Model initialization error: {e}")

    def _load_models(self):
        """Load pre-trained models from disk"""
        try:
            process_model_path = self.models_dir / "process_anomaly.pkl"
            file_model_path = self.models_dir / "file_classifier.pkl"
            scaler_path = self.models_dir / "scaler.pkl"

            # SECURITY: Use joblib instead of pickle for ML models
            # joblib is safer and optimized for numpy arrays
            try:
                import joblib
                use_joblib = True
            except ImportError:
                print("[ML Detector] WARNING: joblib not available, falling back to pickle")
                print("[ML Detector] Install joblib for better security: pip install joblib")
                use_joblib = False

            if process_model_path.exists():
                with open(process_model_path, 'rb') as f:
                    if use_joblib:
                        self.process_anomaly_detector = joblib.load(f)
                    else:
                        # WARNING: pickle.load can execute arbitrary code
                        # Only load from trusted model files
                        self.process_anomaly_detector = pickle.load(f)
                print("[ML Detector] Loaded process anomaly model")

            if file_model_path.exists():
                with open(file_model_path, 'rb') as f:
                    if use_joblib:
                        self.file_classifier = joblib.load(f)
                    else:
                        self.file_classifier = pickle.load(f)
                print("[ML Detector] Loaded file classifier model")

            if scaler_path.exists():
                with open(scaler_path, 'rb') as f:
                    if use_joblib:
                        self.scaler = joblib.load(f)
                    else:
                        self.scaler = pickle.load(f)
                print("[ML Detector] Loaded feature scaler")

        except Exception as e:
            print(f"[ML Detector] Model loading error: {e}")

    def save_models(self):
        """Save trained models to disk"""
        try:
            if self.process_anomaly_detector:
                with open(self.models_dir / "process_anomaly.pkl", 'wb') as f:
                    pickle.dump(self.process_anomaly_detector, f)

            if self.file_classifier:
                with open(self.models_dir / "file_classifier.pkl", 'wb') as f:
                    pickle.dump(self.file_classifier, f)

            with open(self.models_dir / "scaler.pkl", 'wb') as f:
                pickle.dump(self.scaler, f)

            print("[ML Detector] Models saved successfully")

        except Exception as e:
            print(f"[ML Detector] Model saving error: {e}")

    # ============================================================
    # FEATURE EXTRACTION
    # ============================================================

    def extract_process_features(self, process_data: Dict[str, Any]) -> np.ndarray:
        """
        Extract numerical features from process data

        Args:
            process_data: Dictionary containing process information

        Returns:
            Feature vector as numpy array
        """
        features = [
            process_data.get('cpu_percent', 0.0),
            process_data.get('memory_mb', 0.0),
            process_data.get('io_read_count', 0),
            process_data.get('io_write_count', 0),
            process_data.get('network_connections', 0),
            process_data.get('child_processes', 0),
            process_data.get('file_operations', 0),
            process_data.get('registry_operations', 0),
            process_data.get('thread_count', 1),
            process_data.get('handle_count', 0),
        ]

        return np.array(features).reshape(1, -1)

    def extract_file_features(self, file_data: Dict[str, Any]) -> np.ndarray:
        """
        Extract numerical features from file data

        Args:
            file_data: Dictionary containing file information

        Returns:
            Feature vector as numpy array
        """
        features = [
            file_data.get('size_bytes', 0),
            file_data.get('entropy', 0.0),
            file_data.get('pe_sections', 0),
            file_data.get('imports_count', 0),
            file_data.get('exports_count', 0),
            file_data.get('suspicious_api_calls', 0),
            file_data.get('code_to_data_ratio', 0.0),
            file_data.get('packed', 0),  # Boolean as int
            file_data.get('has_signature', 0),  # Boolean as int
            file_data.get('digital_signature_valid', 0),  # Boolean as int
        ]

        return np.array(features).reshape(1, -1)

    def calculate_file_entropy(self, filepath: Path) -> float:
        """
        Calculate Shannon entropy of a file
        High entropy (>7.0) suggests encryption/packing

        Args:
            filepath: Path to file

        Returns:
            Entropy value (0.0 - 8.0)
        """
        try:
            with open(filepath, 'rb') as f:
                data = f.read()

            if not data:
                return 0.0

            # Calculate byte frequency
            byte_counts = defaultdict(int)
            for byte in data:
                byte_counts[byte] += 1

            # Calculate entropy
            entropy = 0.0
            data_len = len(data)

            for count in byte_counts.values():
                if count > 0:
                    probability = count / data_len
                    entropy -= probability * np.log2(probability)

            return entropy

        except Exception as e:
            print(f"[ML Detector] Entropy calculation error: {e}")
            return 0.0

    # ============================================================
    # ANOMALY DETECTION
    # ============================================================

    def detect_process_anomaly(self, process_data: Dict[str, Any]) -> Tuple[bool, float]:
        """
        Detect if process behavior is anomalous

        Args:
            process_data: Process information dictionary

        Returns:
            (is_anomalous, anomaly_score)
        """
        if not ML_AVAILABLE or self.process_anomaly_detector is None:
            # Fallback to rule-based detection
            return self._rule_based_process_detection(process_data)

        try:
            # Extract features
            features = self.extract_process_features(process_data)

            # Scale features
            features_scaled = self.scaler.transform(features)

            # Predict (-1 = anomaly, 1 = normal)
            prediction = self.process_anomaly_detector.predict(features_scaled)[0]

            # Get anomaly score
            anomaly_score = self.process_anomaly_detector.score_samples(features_scaled)[0]

            # Convert score to probability (lower score = more anomalous)
            anomaly_probability = 1.0 / (1.0 + np.exp(anomaly_score))

            is_anomalous = prediction == -1

            # Store for historical analysis
            self.process_history.append({
                'features': features,
                'anomalous': is_anomalous,
                'score': anomaly_probability,
                'timestamp': datetime.now()
            })

            return is_anomalous, anomaly_probability

        except Exception as e:
            print(f"[ML Detector] Process anomaly detection error: {e}")
            return False, 0.0

    def detect_file_threat(self, file_data: Dict[str, Any]) -> Tuple[bool, float, str]:
        """
        Classify file as benign or malicious

        Args:
            file_data: File information dictionary

        Returns:
            (is_malicious, confidence, threat_type)
        """
        if not ML_AVAILABLE or self.file_classifier is None:
            # Fallback to rule-based detection
            return self._rule_based_file_detection(file_data)

        try:
            # Extract features
            features = self.extract_file_features(file_data)

            # Scale features
            features_scaled = self.scaler.transform(features)

            # Predict (0 = benign, 1 = malicious)
            prediction = self.file_classifier.predict(features_scaled)[0]

            # Get prediction probability
            probabilities = self.file_classifier.predict_proba(features_scaled)[0]
            confidence = probabilities[prediction]

            is_malicious = prediction == 1

            # Determine threat type based on features
            threat_type = self._classify_threat_type(file_data, features)

            # Store for historical analysis
            self.file_history.append({
                'features': features,
                'malicious': is_malicious,
                'confidence': confidence,
                'timestamp': datetime.now()
            })

            return is_malicious, confidence, threat_type

        except Exception as e:
            print(f"[ML Detector] File threat detection error: {e}")
            return False, 0.0, "unknown"

    def _classify_threat_type(self, file_data: Dict[str, Any], features: np.ndarray) -> str:
        """Classify specific type of threat based on features"""
        entropy = file_data.get('entropy', 0.0)
        suspicious_apis = file_data.get('suspicious_api_calls', 0)

        # High entropy + encryption APIs = ransomware
        if entropy > 7.5 and suspicious_apis > 10:
            return "ransomware"

        # Network APIs = trojan/RAT
        if file_data.get('network_connections', 0) > 5:
            return "trojan"

        # Code injection APIs = polymorphic
        if suspicious_apis > 20:
            return "polymorphic"

        return "unknown"

    # ============================================================
    # RULE-BASED FALLBACK DETECTION
    # ============================================================

    def _rule_based_process_detection(self, process_data: Dict[str, Any]) -> Tuple[bool, float]:
        """Fallback rule-based process detection when ML unavailable"""
        anomaly_score = 0.0

        # High CPU usage
        if process_data.get('cpu_percent', 0) > 80:
            anomaly_score += 0.3

        # Excessive I/O operations
        if process_data.get('io_write_count', 0) > 1000:
            anomaly_score += 0.3

        # Many child processes (malware spawning)
        if process_data.get('child_processes', 0) > 10:
            anomaly_score += 0.2

        # Excessive network connections
        if process_data.get('network_connections', 0) > 50:
            anomaly_score += 0.2

        is_anomalous = anomaly_score > 0.5

        return is_anomalous, anomaly_score

    def _rule_based_file_detection(self, file_data: Dict[str, Any]) -> Tuple[bool, float, str]:
        """Fallback rule-based file detection when ML unavailable"""
        threat_score = 0.0
        threat_type = "unknown"

        # High entropy (packed/encrypted)
        entropy = file_data.get('entropy', 0.0)
        if entropy > 7.5:
            threat_score += 0.4
            threat_type = "ransomware"

        # Suspicious API calls
        suspicious_apis = file_data.get('suspicious_api_calls', 0)
        if suspicious_apis > 15:
            threat_score += 0.3
            threat_type = "polymorphic"

        # Unsigned or invalid signature
        if not file_data.get('has_signature', False):
            threat_score += 0.2

        # Abnormal code-to-data ratio
        code_ratio = file_data.get('code_to_data_ratio', 0.5)
        if code_ratio < 0.1 or code_ratio > 0.9:
            threat_score += 0.1

        is_malicious = threat_score > 0.5

        return is_malicious, threat_score, threat_type

    # ============================================================
    # TRAINING
    # ============================================================

    def train_on_samples(self, benign_samples: List[Dict], malicious_samples: List[Dict]):
        """
        Train models on labeled samples

        Args:
            benign_samples: List of benign file/process data
            malicious_samples: List of malicious file/process data
        """
        if not ML_AVAILABLE:
            print("[ML Detector] Cannot train: scikit-learn not installed")
            return

        print(f"[ML Detector] Training on {len(benign_samples)} benign + {len(malicious_samples)} malicious samples")

        try:
            # Prepare training data
            X_train = []
            y_train = []

            # Add benign samples (label = 0)
            for sample in benign_samples:
                features = self.extract_file_features(sample)
                X_train.append(features[0])
                y_train.append(0)

            # Add malicious samples (label = 1)
            for sample in malicious_samples:
                features = self.extract_file_features(sample)
                X_train.append(features[0])
                y_train.append(1)

            X_train = np.array(X_train)
            y_train = np.array(y_train)

            # Fit scaler
            self.scaler.fit(X_train)
            X_train_scaled = self.scaler.transform(X_train)

            # Train classifier
            self.file_classifier.fit(X_train_scaled, y_train)

            # Train anomaly detector (on benign data only)
            benign_features = X_train_scaled[y_train == 0]
            self.process_anomaly_detector.fit(benign_features)

            # Save models
            self.save_models()

            print("[ML Detector] Training complete")

        except Exception as e:
            print(f"[ML Detector] Training error: {e}")

    def generate_report(self) -> Dict[str, Any]:
        """Generate detection statistics report"""
        total_detections = self.true_positives + self.false_positives
        accuracy = self.true_positives / total_detections if total_detections > 0 else 0.0

        return {
            "ml_detector": {
                "ml_available": ML_AVAILABLE,
                "total_detections": total_detections,
                "true_positives": self.true_positives,
                "false_positives": self.false_positives,
                "accuracy": accuracy,
                "process_samples": len(self.process_history),
                "file_samples": len(self.file_history),
                "models_trained": self.file_classifier is not None
            }
        }


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example ML detector usage"""
    print("="*70)
    print("ML-BASED ANOMALY DETECTION ENGINE")
    print("="*70)

    detector = MLAnomalyDetector()

    # Example: Detect suspicious process
    process_data = {
        'pid': 1234,
        'name': 'suspicious.exe',
        'cpu_percent': 95.0,
        'memory_mb': 500.0,
        'io_read_count': 100,
        'io_write_count': 5000,  # High write activity (ransomware indicator)
        'network_connections': 20,
        'child_processes': 5,
        'file_operations': 1000,
        'registry_operations': 50,
        'thread_count': 10,
        'handle_count': 100
    }

    is_anomalous, score = detector.detect_process_anomaly(process_data)

    print(f"\n[Process Analysis]")
    print(f"Process: {process_data['name']} (PID {process_data['pid']})")
    print(f"Anomalous: {is_anomalous}")
    print(f"Anomaly Score: {score:.2f}")

    # Example: Analyze suspicious file
    file_data = {
        'filepath': 'C:\\Users\\Downloads\\suspicious.exe',
        'size_bytes': 524288,
        'entropy': 7.8,  # High entropy (packed/encrypted)
        'pe_sections': 5,
        'imports_count': 50,
        'exports_count': 0,
        'suspicious_api_calls': 25,  # Many suspicious APIs
        'code_to_data_ratio': 0.3,
        'packed': 1,
        'has_signature': 0,  # No digital signature
        'digital_signature_valid': 0
    }

    is_malicious, confidence, threat_type = detector.detect_file_threat(file_data)

    print(f"\n[File Analysis]")
    print(f"File: {file_data['filepath']}")
    print(f"Malicious: {is_malicious}")
    print(f"Confidence: {confidence:.2f}")
    print(f"Threat Type: {threat_type}")

    # Generate report
    report = detector.generate_report()
    print(f"\n[Statistics]")
    print(f"ML Available: {report['ml_detector']['ml_available']}")
    print(f"Total Detections: {report['ml_detector']['total_detections']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
