"""
Rule-Based Security Checks
Mathematical validation that runs before ML model
"""

from datetime import datetime
from typing import Dict, Tuple
from features import calculate_distance, calculate_minutes_since_last_login


def check_impossible_travel(event: Dict, user_baseline: Dict) -> Tuple[bool, str]:
    """
    Check if travel from last login to current login is physically impossible.
    
    Physics constraint: Maximum commercial aviation speed ≈ 900 km/h
    
    Args:
        event: Current login event
        user_baseline: User's baseline with last login location and time
        
    Returns:
        (is_impossible: bool, reason: str)
    """
    try:
        # Calculate distance
        distance_km = calculate_distance(
            user_baseline['last_login_lat'],
            user_baseline['last_login_long'],
            event['latitude'],
            event['longitude']
        )
        
        # Calculate time elapsed
        minutes_elapsed = calculate_minutes_since_last_login(
            event['timestamp'],
            user_baseline['last_login_time']
        )
        
        # Avoid division by zero
        if minutes_elapsed == 0:
            return False, ""
        
        # Calculate required velocity
        hours_elapsed = minutes_elapsed / 60
        velocity_kmh = distance_km / hours_elapsed
        
        # Check against physical constraint
        MAX_SPEED = 900  # km/h (commercial aviation)
        
        if velocity_kmh > MAX_SPEED:
            reason = f"Impossible travel: {distance_km:.0f} km in {minutes_elapsed} min (requires {velocity_kmh:.0f} km/h)"
            return True, reason
        
        return False, ""
        
    except Exception as e:
        print(f"Impossible travel check error: {e}")
        return False, ""


def check_brute_force(failed_attempts: int) -> Tuple[bool, str]:
    """
    Check if failed attempts indicate brute force attack.
    
    Args:
        failed_attempts: Number of failed login attempts
        
    Returns:
        (is_brute_force: bool, reason: str)
    """
    THRESHOLD = 10
    
    if failed_attempts > THRESHOLD:
        reason = f"Brute force detected: {failed_attempts} failed attempts"
        return True, reason
    
    return False, ""


def check_geofencing(country: str, allowed_countries: list = None) -> Tuple[bool, str]:
    """
    Check if login from restricted geographic region.
    Optional: Can add country-based restrictions.
    
    Args:
        country: Current login country
        allowed_countries: Optional list of allowed countries
        
    Returns:
        (is_restricted: bool, reason: str)
    """
    # For hackathon, you can leave this simple or skip
    # In production, you might restrict certain high-risk countries
    
    # Example: Restrict known high-risk regions
    HIGH_RISK_COUNTRIES = []  # Add countries if needed for demo
    
    if country in HIGH_RISK_COUNTRIES:
        reason = f"Login from restricted country: {country}"
        return True, reason
    
    return False, ""


def apply_rules(event: Dict, user_baseline: Dict) -> Dict:
    """
    Apply all rule-based checks.
    
    Args:
        event: Current login event
        user_baseline: User's baseline behavior
        
    Returns:
        Dictionary with rule check results
    """
    results = {
        "passed": True,
        "blocked": False,
        "reason": "",
        "checks": {}
    }
    
    # Check 1: Impossible travel
    impossible, reason = check_impossible_travel(event, user_baseline)
    results["checks"]["impossible_travel"] = impossible
    if impossible:
        results["passed"] = False
        results["blocked"] = True
        results["reason"] = reason
        return results
    
    # Check 2: Brute force
    brute_force, reason = check_brute_force(event['failed_attempts'])
    results["checks"]["brute_force"] = brute_force
    if brute_force:
        results["passed"] = False
        results["blocked"] = True
        results["reason"] = reason
        return results
    
    # Check 3: Geofencing (optional)
    restricted, reason = check_geofencing(event['country'])
    results["checks"]["geofencing"] = restricted
    if restricted:
        results["passed"] = False
        results["blocked"] = True
        results["reason"] = reason
        return results
    
    return results