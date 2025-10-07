"""
ML Model for Anomaly Detection
Updated to use 7 meaningful features
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from features import extract_features, get_feature_importance
from typing import Dict, Tuple


# Initialize Isolation Forest model
# contamination=0.1 means we expect ~10% of data to be anomalies
clf = IsolationForest(
    n_estimators=100,
    contamination=0.1,
    random_state=42,
    max_samples='auto'
)

# Train on dummy data initially (will be replaced when you have real training data)
# Shape: (100, 7) - 100 samples, 7 features
dummy_data = np.random.rand(100, 7)
clf.fit(dummy_data)


def train_model(training_data: np.ndarray):
    """
    Train or retrain the model with real data.
    
    Args:
        training_data: NumPy array of shape (n_samples, 7)
    """
    global clf
    clf.fit(training_data)
    print(f"✅ Model trained on {len(training_data)} samples")


def detect_anomaly(event: Dict, user_baseline: Dict) -> Tuple[float, Dict]:
    """
    Detect anomaly using ML model with engineered features.
    
    Args:
        event: Current login event dictionary
        user_baseline: User's baseline behavior dictionary
        
    Returns:
        (risk_score: float, feature_dict: Dict)
        - risk_score: 0-100, higher = more risky
        - feature_dict: Dictionary of feature values for interpretability
    """
    
    # Extract 7 features
    features = extract_features(event, user_baseline)
    
    # Get anomaly score from Isolation Forest
    # Negative values = anomalies, Positive values = normal
    anomaly_score = clf.decision_function(features)[0]
    
    # Convert to 0-100 risk score
    # More negative anomaly_score → Higher risk
    # Typical range of anomaly_score is roughly [-0.5, 0.5]
    # We normalize and invert it
    
    # Normalize to [0, 1] range approximately
    normalized = (anomaly_score + 0.5) / 1.0
    normalized = max(0, min(1, normalized))  # Clamp to [0, 1]
    
    # Invert: low score = high risk
    risk_score = int((1 - normalized) * 100)
    risk_score = max(0, min(100, risk_score))  # Ensure [0, 100]
    
    # Get feature values for interpretability
    feature_dict = get_feature_importance(features)
    
    return float(risk_score), feature_dict


if __name__ == "__main__":
    """Test the model with sample data."""
    
    # Sample user baseline
    test_baseline = {
        "usual_latitude": 19.0760,
        "usual_longitude": 72.8777,
        "usual_countries": ["India"],
        "usual_devices": ["MacBook-Chrome"],
        "avg_login_hour": 10,
        "last_login_time": "2025-10-07T10:00:00Z",
        "last_login_lat": 19.0760,
        "last_login_long": 72.8777,
        "success_rate_30d": 0.98
    }
    
    # Test 1: Normal login
    normal_event = {
        "user_id": "test_user",
        "timestamp": "2025-10-07T10:30:00Z",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "country": "India",
        "device": "MacBook-Chrome",
        "failed_attempts": 0
    }
    
    risk, features = detect_anomaly(normal_event, test_baseline)
    print(f"\n🔵 Normal Login:")
    print(f"Risk Score: {risk}/100")
    print(f"Features: {features}")
    
    # Test 2: Suspicious login
    suspicious_event = {
        "user_id": "test_user",
        "timestamp": "2025-10-08T02:30:00Z",
        "latitude": 44.4268,
        "longitude": 26.1025,
        "country": "Romania",
        "device": "Windows-Chrome",
        "failed_attempts": 5
    }
    
    risk, features = detect_anomaly(suspicious_event, test_baseline)
    print(f"\n🔴 Suspicious Login:")
    print(f"Risk Score: {risk}/100")
    print(f"Features: {features}")