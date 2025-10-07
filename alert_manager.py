# alert_manager.py

from datetime import datetime

def send_alert(user_id: str, risk_score: int):
    """
    Simulates sending a security alert.

    In a real-world scenario, this function would integrate with an email
    service (like SendGrid), SMS gateway (like Twilio), or a messaging
    platform (like Slack) to notify the appropriate parties.

    Args:
        user_id: The ID of the user triggering the alert.
        risk_score: The calculated risk score (0-100) of the event.
    """
    
    timestamp = datetime.utcnow().isoformat()
    
    # Determine alert severity based on risk score
    if risk_score >= 85:
        severity = "CRITICAL"
        subject = f"CRITICAL Security Alert: High-Risk Activity Detected for User {user_id}"
        details = f"A login event with a risk score of {risk_score} was detected and automatically BLOCKED. User credentials have been rotated as a precaution."
    else:
        severity = "HIGH"
        subject = f"HIGH Security Alert: Suspicious Login Challenged for User {user_id}"
        details = f"A suspicious login event with a risk score of {risk_score} was detected. The user is being prompted with a 2FA challenge."

    # Print the alert to the console to simulate sending it
    print("\n" + "="*50)
    print(f"🚨 ALERT DISPATCHED 🚨")
    print("="*50)
    print(f"Timestamp: {timestamp}")
    print(f"User ID:   {user_id}")
    print(f"Severity:  {severity}")
    print(f"Subject:   {subject}")
    print(f"Details:   {details}")
    print("="*50 + "\n")