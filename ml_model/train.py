"""
ML Model Training Script
Trains: Random Forest, XGBoost, LightGBM, Isolation Forest
Saves all models and preprocessing artifacts
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(__file__)
DATA_PATH   = os.path.join(BASE_DIR, "data", "network_traffic.csv")
MODELS_DIR  = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

# ─── Feature columns used for training ────────────────────────────────────────
FEATURE_COLS = [
    'packet_size', 'duration', 'byte_rate', 'packet_rate',
    'connections_per_sec', 'source_port', 'destination_port'
]
CAT_COLS = ['protocol', 'flags']
TARGET   = 'label'


def load_and_preprocess():
    print("=" * 60)
    print("  AI Cyber Threat Detection — Model Training")
    print("=" * 60)

    if not os.path.exists(DATA_PATH):
        print("[ERROR] Dataset not found. Run generate_data.py first.")
        raise FileNotFoundError(f"Missing dataset: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    print(f"\n[INFO] Loaded {len(df)} samples")

    # Encode categorical features
    protocol_enc = LabelEncoder()
    flags_enc    = LabelEncoder()
    df['protocol_enc'] = protocol_enc.fit_transform(df['protocol'].fillna('TCP'))
    df['flags_enc']    = flags_enc.fit_transform(df['flags'].fillna('ACK'))

    all_features = FEATURE_COLS + ['protocol_enc', 'flags_enc']

    X = df[all_features].values
    y_raw = df[TARGET].values

    # Encode labels
    label_enc = LabelEncoder()
    y = label_enc.fit_transform(y_raw)
    print(f"[INFO] Classes: {list(label_enc.classes_)}")

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train / Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )

    # Save encoders and scaler
    with open(os.path.join(MODELS_DIR, "label_encoder.pkl"), "wb") as f:
        pickle.dump(label_enc, f)
    with open(os.path.join(MODELS_DIR, "scaler.pkl"), "wb") as f:
        pickle.dump(scaler, f)
    with open(os.path.join(MODELS_DIR, "protocol_encoder.pkl"), "wb") as f:
        pickle.dump(protocol_enc, f)
    with open(os.path.join(MODELS_DIR, "flags_encoder.pkl"), "wb") as f:
        pickle.dump(flags_enc, f)

    print("[INFO] Preprocessing artifacts saved.")
    return X_train, X_test, y_train, y_test, label_enc, X_scaled, y


def train_random_forest(X_train, X_test, y_train, y_test, label_enc):
    print("\n[1/4] Training Random Forest Classifier...")
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    )
    rf.fit(X_train, y_train)
    y_pred = rf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"    Accuracy: {acc:.4f} ({acc*100:.2f}%)")
    print(f"\n    Classification Report:")
    print(classification_report(y_test, y_pred, target_names=label_enc.classes_, digits=3))

    with open(os.path.join(MODELS_DIR, "random_forest.pkl"), "wb") as f:
        pickle.dump(rf, f)
    print("    [SAVED] random_forest.pkl")
    return rf


def train_xgboost(X_train, X_test, y_train, y_test, label_enc):
    print("\n[2/4] Training XGBoost Classifier...")
    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            use_label_encoder=False,
            eval_metric='mlogloss',
            random_state=42,
            n_jobs=-1,
            verbosity=0
        )
        xgb.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        y_pred = xgb.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        print(f"    Accuracy: {acc:.4f} ({acc*100:.2f}%)")

        with open(os.path.join(MODELS_DIR, "xgboost.pkl"), "wb") as f:
            pickle.dump(xgb, f)
        print("    [SAVED] xgboost.pkl")
        return xgb
    except ImportError:
        print("    [SKIP] XGBoost not installed. Run: pip install xgboost")
        return None


def train_lightgbm(X_train, X_test, y_train, y_test, label_enc):
    print("\n[3/4] Training LightGBM Classifier...")
    try:
        import lightgbm as lgb
        lgbm = lgb.LGBMClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            num_leaves=31,
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        lgbm.fit(X_train, y_train)
        y_pred = lgbm.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        print(f"    Accuracy: {acc:.4f} ({acc*100:.2f}%)")

        with open(os.path.join(MODELS_DIR, "lightgbm.pkl"), "wb") as f:
            pickle.dump(lgbm, f)
        print("    [SAVED] lightgbm.pkl")
        return lgbm
    except ImportError:
        print("    [SKIP] LightGBM not installed. Run: pip install lightgbm")
        return None


def train_isolation_forest(X_scaled):
    print("\n[4/4] Training Isolation Forest (Anomaly Detection)...")
    iso = IsolationForest(
        n_estimators=100,
        contamination=0.15,
        random_state=42,
        n_jobs=-1
    )
    iso.fit(X_scaled)
    scores = iso.decision_function(X_scaled)
    print(f"    Anomaly score range: [{scores.min():.4f}, {scores.max():.4f}]")

    with open(os.path.join(MODELS_DIR, "isolation_forest.pkl"), "wb") as f:
        pickle.dump(iso, f)
    print("    [SAVED] isolation_forest.pkl")
    return iso


def save_feature_info():
    """Save feature column order for inference."""
    feature_info = {
        'numeric_features': FEATURE_COLS,
        'categorical_features': CAT_COLS,
        'all_features': FEATURE_COLS + ['protocol_enc', 'flags_enc']
    }
    with open(os.path.join(MODELS_DIR, "feature_info.pkl"), "wb") as f:
        pickle.dump(feature_info, f)
    print("\n    [SAVED] feature_info.pkl")


def main():
    X_train, X_test, y_train, y_test, label_enc, X_scaled, y = load_and_preprocess()

    rf   = train_random_forest(X_train, X_test, y_train, y_test, label_enc)
    xgb  = train_xgboost(X_train, X_test, y_train, y_test, label_enc)
    lgbm = train_lightgbm(X_train, X_test, y_train, y_test, label_enc)
    iso  = train_isolation_forest(X_scaled)

    save_feature_info()

    print("\n" + "=" * 60)
    print("  Training Complete! All models saved to ml_model/models/")
    print("=" * 60)


if __name__ == "__main__":
    main()
