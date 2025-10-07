"""
Simple JSON-based storage for user baselines and login events
"""

import json
import os
from typing import Dict, Optional


DATA_DIR = "data"
USER_BASELINES_FILE = os.path.join(DATA_DIR, "user_baselines.json")
LOGIN_EVENTS_FILE = os.path.join(DATA_DIR, "login_events.json")


def ensure_data_dir():
    """Create data directory if it doesn't exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_user_baseline(user_id: str) -> Optional[Dict]:
    """
    Load user baseline from JSON file.
    
    Args:
        user_id: User identifier
        
    Returns:
        User baseline dictionary or None if not found
    """
    try:
        if not os.path.exists(USER_BASELINES_FILE):
            return None
            
        with open(USER_BASELINES_FILE, 'r') as f:
            baselines = json.load(f)
        
        return baselines.get(user_id)
    except Exception as e:
        print(f"Error loading user baseline: {e}")
        return None


def save_user_baselines(baselines: Dict):
    """
    Save all user baselines to JSON file.
    
    Args:
        baselines: Dictionary of all user baselines
    """
    try:
        ensure_data_dir()
        with open(USER_BASELINES_FILE, 'w') as f:
            json.dump(baselines, f, indent=2)
    except Exception as e:
        print(f"Error saving user baselines: {e}")


def load_all_user_baselines() -> Dict:
    """Load all user baselines."""
    try:
        if not os.path.exists(USER_BASELINES_FILE):
            return {}
            
        with open(USER_BASELINES_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading baselines: {e}")
        return {}


def update_user_baseline(user_id: str, event: Dict):
    """
    Update user baseline after successful login.
    
    Args:
        user_id: User identifier
        event: Login event dictionary
    """
    try:
        baselines = load_all_user_baselines()
        
        if user_id in baselines:
            baseline = baselines[user_id]
            
            # Update last login info
            baseline['last_login_time'] = event['timestamp']
            baseline['last_login_lat'] = event['latitude']
            baseline['last_login_long'] = event['longitude']
            
            # Add country if new
            if event['country'] not in baseline['usual_countries']:
                baseline['usual_countries'].append(event['country'])
            
            # Add device if new
            if event['device'] not in baseline['usual_devices']:
                baseline['usual_devices'].append(event['device'])
            
            baselines[user_id] = baseline
            save_user_baselines(baselines)
            
    except Exception as e:
        print(f"Error updating user baseline: {e}")


def log_login_event(event: Dict, risk_score: float, action: str):
    """
    Append login event to history log.
    
    Args:
        event: Login event dictionary
        risk_score: Calculated risk score
        action: Action taken (allowed/blocked/challenged)
    """
    try:
        ensure_data_dir()
        
        # Load existing events
        events = []
        if os.path.exists(LOGIN_EVENTS_FILE):
            with open(LOGIN_EVENTS_FILE, 'r') as f:
                events = json.load(f)
        
        # Add new event
        log_entry = {
            **event,
            "risk_score": risk_score,
            "action": action
        }
        events.append(log_entry)
        
        # Keep only last 1000 events (prevent file from growing too large)
        events = events[-1000:]
        
        # Save
        with open(LOGIN_EVENTS_FILE, 'w') as f:
            json.dump(events, f, indent=2)
            
    except Exception as e:
        print(f"Error logging event: {e}")