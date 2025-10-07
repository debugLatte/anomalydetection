"""
Feature Engineering Module
Converts raw login events into numerical features for ML model
"""

import numpy as np
from datetime import datetime
from geopy.distance import geodesic
from typing import Dict, List


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate great circle distance between two points using Haversine formula.
    
    Args:
        lat1, lon1: First location coordinates
        lat2, lon2: Second location coordinates
        
    Returns:
        Distance in kilometers
    """
    try:
        coord1 = (lat1, lon1)
        coord2 = (lat2, lon2)
        distance = geodesic(coord1, coord2).kilometers
        return round(distance, 2)
    except Exception as e:
        print(f"Distance calculation error: {e}")
        return 0.0


def calculate_hour_deviation(current_hour: int, usual_hour: int) -> float:
    """
    Calculate deviation from usual login hour, handling 24-hour wrap-around.
    
    Args:
        current_hour: Hour of current login (0-23)
        usual_hour: User's typical login hour (0-23)
        
    Returns:
        Deviation in hours (0-12)
    """
    deviation = abs(current_hour - usual_hour)
    
    # Handle wrap-around (e.g., 23 to 1 is 2 hours, not 22 hours)
    if deviation > 12:
        deviation = 24 - deviation
        
    return float(deviation)


def calculate_minutes_since_last_login(current_time: str, last_login_time: str) -> int:
    """
    Calculate time elapsed since last login.
    
    Args:
        current_time: Current login timestamp (ISO format)
        last_login_time: Last login timestamp (ISO format)
        
    Returns:
        Minutes elapsed
    """
    try:
        current = datetime.fromisoformat(current_time.replace('Z', '+00:00'))
        last = datetime.fromisoformat(last_login_time.replace('Z', '+00:00'))
        delta = current - last
        minutes = int(delta.total_seconds() / 60)
        return max(0, minutes)  # Ensure non-negative
    except Exception as e:
        print(f"Time calculation error: {e}")
        return 0


def extract_features(event: Dict, user_baseline: Dict) -> np.ndarray:
    """
    Extract 7 numerical features from login event and user baseline.
    
    Features:
    1. distance_from_usual_km (continuous)
    2. is_new_country (binary)
    3. hour_deviation_from_usual (continuous)
    4. minutes_since_last_login (continuous)
    5. is_new_device (binary)
    6. failed_attempts_current_session (discrete)
    7. success_rate_last_30d (continuous)
    
    Args:
        event: Current login event dictionary
        user_baseline: User's baseline behavior dictionary
        
    Returns:
        NumPy array of shape (1, 7) containing feature values
    """
    
    # Feature 1: Distance from usual location
    distance_km = calculate_distance(
        event['latitude'],
        event['longitude'],
        user_baseline['usual_latitude'],
        user_baseline['usual_longitude']
    )
    
    # Feature 2: Is new country (binary)
    is_new_country = 1 if event['country'] not in user_baseline['usual_countries'] else 0
    
    # Feature 3: Hour deviation from usual
    current_hour = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00')).hour
    hour_deviation = calculate_hour_deviation(current_hour, user_baseline['avg_login_hour'])
    
    # Feature 4: Minutes since last login
    minutes_since_last = calculate_minutes_since_last_login(
        event['timestamp'],
        user_baseline['last_login_time']
    )
    
    # Feature 5: Is new device (binary)
    is_new_device = 1 if event['device'] not in user_baseline['usual_devices'] else 0
    
    # Feature 6: Failed attempts (from event)
    failed_attempts = event['failed_attempts']
    
    # Feature 7: Success rate (from baseline)
    success_rate = user_baseline['success_rate_30d']
    
    # Construct feature vector
    features = np.array([
        distance_km,
        is_new_country,
        hour_deviation,
        minutes_since_last,
        is_new_device,
        failed_attempts,
        success_rate
    ]).reshape(1, -1)
    
    return features


def get_feature_names() -> List[str]:
    """Return list of feature names for interpretation."""
    return [
        "distance_from_usual_km",
        "is_new_country",
        "hour_deviation_from_usual",
        "minutes_since_last_login",
        "is_new_device",
        "failed_attempts_current_session",
        "success_rate_last_30d"
    ]


def get_feature_importance(features: np.ndarray, feature_names: List[str] = None) -> Dict[str, float]:
    """
    Return feature values as dictionary for interpretability.
    
    Args:
        features: Feature array from extract_features
        feature_names: Optional list of feature names
        
    Returns:
        Dictionary mapping feature names to values
    """
    if feature_names is None:
        feature_names = get_feature_names()
    
    feature_dict = {}
    for i, name in enumerate(feature_names):
        feature_dict[name] = float(features[0][i])
    
    return feature_dict