"""
ML Inference Engine
Loads trained models and provides real-time threat predictions.
Falls back to rule-based classification if models not trained yet.
"""

import os
import pickle
import numpy as np
from typing import Dict, Any

# Root of the project repository
REPO_ROOT  = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MODELS_DIR = os.path.join(REPO_ROOT, "ml_model", "models")

# ─── Severity Mapping ─────────────────────────────────────────────────────────
SEVERITY_MAP = {
    'Normal':       'Low',
    'Phishing':     'Medium',
    'PortScan':     'Medium',
    'SQLInjection': 'High',
    'BruteForce':   'High',
    'Botnet':       'High',
    'Malware':      'Critical',
    'Ransomware':   'Critical',
    'DDoS':         'Critical',
}

PROTOCOL_MAP = {'TCP': 0, 'UDP': 1, 'ICMP': 2, 'HTTP': 3, 'HTTPS': 4, 'DNS': 5, 'FTP': 6, 'SSH': 7}
FLAGS_MAP    = {'SYN': 0, 'ACK': 1, 'PSH-ACK': 2, 'FIN': 3, 'RST': 4, 'SYN-ACK': 5, 'URG': 6}


class ThreatPredictor:
    def __init__(self):
        self.rf_model    = None
        self.xgb_model   = None
        self.lgbm_model  = None
        self.iso_forest  = None
        self.label_enc   = None
        self.scaler      = None
        self.proto_enc   = None
        self.flags_enc   = None
        self.models_loaded = False
        self._load_models()

    def _load_models(self):
        """Attempt to load trained ML models from disk."""
        models_path = os.path.abspath(MODELS_DIR)
        required = ["random_forest.pkl", "label_encoder.pkl", "scaler.pkl"]

        if not all(os.path.exists(os.path.join(models_path, f)) for f in required):
            print(f"[ML] Trained models not found in {models_path} — using rule-based fallback.")
            return

        try:
            with open(os.path.join(models_path, "random_forest.pkl"), "rb") as f:
                self.rf_model = pickle.load(f)
            with open(os.path.join(models_path, "label_encoder.pkl"), "rb") as f:
                self.label_enc = pickle.load(f)
            with open(os.path.join(models_path, "scaler.pkl"), "rb") as f:
                self.scaler = pickle.load(f)

            iso_path = os.path.join(models_path, "isolation_forest.pkl")
            if os.path.exists(iso_path):
                with open(iso_path, "rb") as f:
                    self.iso_forest = pickle.load(f)

            xgb_path = os.path.join(models_path, "xgboost.pkl")
            if os.path.exists(xgb_path):
                with open(xgb_path, "rb") as f:
                    self.xgb_model = pickle.load(f)

            lgbm_path = os.path.join(models_path, "lightgbm.pkl")
            if os.path.exists(lgbm_path):
                with open(lgbm_path, "rb") as f:
                    self.lgbm_model = pickle.load(f)

            self.models_loaded = True
            print(f"[ML] All models loaded successfully from {models_path}.")
        except Exception as e:
            print(f"[ML] Model loading failed: {e} — using rule-based fallback.")

    def _extract_features(self, data: Dict[str, Any]) -> np.ndarray:
        protocol_enc = PROTOCOL_MAP.get(data.get('protocol', 'TCP'), 0)
        flags_enc    = FLAGS_MAP.get(data.get('flags', 'ACK'), 1)

        features = np.array([[
            float(data.get('packet_size', 512)),
            float(data.get('duration', 0.5)),
            float(data.get('byte_rate', 5000)),
            float(data.get('packet_rate', 20)),
            float(data.get('connections_per_sec', 5)),
            float(data.get('source_port', 54321)),
            float(data.get('destination_port', 80)),
            float(protocol_enc),
            float(flags_enc),
        ]])
        return features

    def _rule_based_classify(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Heuristic fallback classifier when ML models are unavailable."""
        packet_rate  = float(data.get('packet_rate', 20))
        byte_rate    = float(data.get('byte_rate', 5000))
        conn_per_sec = float(data.get('connections_per_sec', 5))
        dst_port     = int(data.get('destination_port', 80))
        packet_size  = float(data.get('packet_size', 512))

        if packet_rate > 2000 and conn_per_sec > 300:
            attack, conf = 'DDoS', 0.91
        elif conn_per_sec > 80 and dst_port in [22, 23, 3389, 21]:
            attack, conf = 'BruteForce', 0.85
        elif dst_port in [3306, 5432, 1433] and packet_size > 900:
            attack, conf = 'SQLInjection', 0.82
        elif byte_rate > 400000 and packet_size > 1300:
            attack, conf = 'Ransomware', 0.88
        elif dst_port in [6667, 4444, 1337] and conn_per_sec > 10:
            attack, conf = 'Botnet', 0.79
        elif packet_rate > 800 and packet_size < 60:
            attack, conf = 'PortScan', 0.87
        elif dst_port in [25, 465, 587] and packet_size > 600:
            attack, conf = 'Phishing', 0.75
        elif byte_rate > 10000 and dst_port in [4444, 6666, 8888]:
            attack, conf = 'Malware', 0.80
        else:
            attack, conf = 'Normal', 0.94

        return {
            'attack_type':     attack,
            'severity':        SEVERITY_MAP.get(attack, 'Low'),
            'confidence_score': conf,
            'ml_model':        'RuleBasedFallback',
            'is_anomaly':      attack != 'Normal'
        }

    def predict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Main prediction entry point."""
        if not self.models_loaded:
            return self._rule_based_classify(data)

        try:
            features = self._extract_features(data)
            scaled   = self.scaler.transform(features)

            # Primary: Random Forest
            rf_pred  = self.rf_model.predict(scaled)[0]
            rf_proba = self.rf_model.predict_proba(scaled)[0]
            rf_conf  = float(np.max(rf_proba))
            attack   = self.label_enc.inverse_transform([rf_pred])[0]

            # Ensemble with XGBoost if available
            if self.xgb_model:
                xgb_pred  = self.xgb_model.predict(scaled)[0]
                xgb_label = self.label_enc.inverse_transform([xgb_pred])[0]
                if xgb_label == attack:
                    rf_conf = min(rf_conf + 0.03, 1.0)

            # Anomaly detection
            is_anomaly = False
            if self.iso_forest:
                iso_score = self.iso_forest.decision_function(scaled)[0]
                is_anomaly = iso_score < -0.1

            return {
                'attack_type':     attack,
                'severity':        SEVERITY_MAP.get(attack, 'Low'),
                'confidence_score': round(rf_conf, 4),
                'ml_model':        'RandomForest+XGBoost',
                'is_anomaly':      is_anomaly or (attack != 'Normal')
            }
        except Exception as e:
            print(f"[ML] Prediction error: {e}")
            return self._rule_based_classify(data)


# Singleton instance
predictor = ThreatPredictor()
