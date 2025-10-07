"""
FastAPI Main Application
Updated with 4-layer hybrid model
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Import modules
from model import detect_anomaly
from features import extract_features
from rules import apply_rules
from storage import load_user_baseline, update_user_baseline, log_login_event
from alert_manager import send_alert
from darkweb_moniter import check_darkweb
from utils.rotation_engine import auto_rotate_secret


# Initialize FastAPI app
app = FastAPI(
    title="Credential Guardian API - Enhanced",
    version="2.0",
    description="Multi-layer security system with ML + Rules"
)


# Updated data model for incoming login events
class LoginEvent(BaseModel):
    user_id: str
    timestamp: str  # ISO format: "2025-10-07T10:30:00Z"
    latitude: float
    longitude: float
    country: str
    device: str
    failed_attempts: int


@app.post("/analyze/")
async def analyze_event(event: LoginEvent):
    """
    Analyze login event using 4-layer hybrid model:
    Layer 1: Rule-based checks (impossible travel, brute force)
    Layer 2: Feature engineering (7 features)
    Layer 3: ML anomaly detection
    Layer 4: Risk-based response
    """
    
    event_dict = event.dict()
    
    # Load user baseline
    user_baseline = load_user_baseline(event.user_id)
    
    if not user_baseline:
        return {
            "error": "User not found",
            "message": f"No baseline found for user {event.user_id}. Please create user profile first."
        }
    
    # LAYER 1: Rule-Based Checks
    rule_results = apply_rules(event_dict, user_baseline)
    
    if rule_results["blocked"]:
        # Immediate block without ML
        log_login_event(event_dict, risk_score=100, action="blocked_by_rules")
        send_alert(event.user_id, 100)
        
        return {
            "user_id": event.user_id,
            "risk_score": 100,
            "action": "BLOCKED",
            "reason": rule_results["reason"],
            "layer": "Layer 1 (Rules)",
            "rule_checks": rule_results["checks"],
            "auto_rotated": False,
            "darkweb_status": "Not checked (blocked by rules)"
        }
    
    # LAYER 2 & 3: Feature Engineering + ML Model
    try:
        risk_score, feature_values = detect_anomaly(event_dict, user_baseline)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML model error: {str(e)}")
    
    # LAYER 4: Risk-Based Decision
    action = "unknown"
    auto_rotated = False
    response_details = {}
    
    if risk_score >= 85:
        # CRITICAL RISK: Block + Rotate + Alert
        action = "BLOCKED"
        auto_rotate_secret(event.user_id)
        send_alert(event.user_id, risk_score)
        auto_rotated = True
        response_details = {
            "severity": "critical",
            "actions_taken": [
                "Login blocked",
                "Credentials rotated",
                "Security team alerted",
                "User notified"
            ]
        }
        
    elif risk_score >= 65:
        # HIGH RISK: Challenge with 2FA
        action = "CHALLENGE"
        response_details = {
            "severity": "high",
            "actions_taken": [
                "Login challenged",
                "2FA required",
                "User notified"
            ],
            "challenge_type": "2FA + Security Questions"
        }
        
    elif risk_score >= 45:
        # MEDIUM RISK: Allow but monitor
        action = "ALLOWED_MONITORED"
        response_details = {
            "severity": "medium",
            "actions_taken": [
                "Login allowed",
                "Enhanced monitoring enabled",
                "Session timeout reduced"
            ]
        }
        
    else:
        # LOW RISK: Normal allow
        action = "ALLOWED"
        response_details = {
            "severity": "low",
            "actions_taken": ["Normal login"]
        }
    
    # Update user baseline if login allowed
    if action in ["ALLOWED", "ALLOWED_MONITORED"]:
        update_user_baseline(event.user_id, event_dict)
    
    # Log event
    log_login_event(event_dict, risk_score, action)
    
    # Dark web check (async in background for high risk)
    darkweb_status = "Not checked"
    if risk_score >= 65:
        darkweb_status = check_darkweb(event.user_id)
    
    # Return comprehensive response
    return {
        "user_id": event.user_id,
        "risk_score": risk_score,
        "action": action,
        "layer": "Layer 3 (ML Model)",
        "auto_rotated": auto_rotated,
        "darkweb_status": darkweb_status,
        "rule_checks": rule_results["checks"],
        "feature_values": feature_values,
        "response_details": response_details,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/")
async def root():
    """Root endpoint with system info."""
    return {
        "message": "✅ Credential Guardian API v2.0 Running 🚀",
        "features": "4-Layer Hybrid Model (Rules + ML)",
        "endpoints": {
            "/analyze/": "POST - Analyze login event",
            "/health": "GET - System health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model": "Isolation Forest (7 features)",
        "layers": 4
    }