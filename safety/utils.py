from math import radians, cos, sin, asin, sqrt
from datetime import datetime, timezone, timedelta
from .models import Incident

def haversine(lon1, lat1, lon2, lat2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    """
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

def calculate_danger_score(lat, lng, incidents_in_radius):
    """
    Danger Score = (Incident Count × 2) + (Recent Incidents × 3) + (Night Time Factor × 2) + (Severity Weight)
    
    Severity Weights:
    - theft = 2
    - accident = 3
    - harassment = 5
    - murder = 8
    
    Night incidents: +2
    Recent incidents (last 48h): higher weight
    """
    score = 0
    incident_count = len(incidents_in_radius)
    score += incident_count * 2

    severity_weights = {
        'theft': 2,
        'accident': 3,
        'harassment': 5,
        'murder': 8
    }

    now = datetime.now(timezone.utc)
    recent_threshold = now - timedelta(hours=48)
    
    recent_incidents_count = 0
    total_severity_weight = 0
    night_factor_count = 0

    for incident in incidents_in_radius:
        # Severity weight
        total_severity_weight += severity_weights.get(incident.incident_type.lower(), 1)

        # Recent incidents (last 48h)
        if incident.created_at >= recent_threshold:
            recent_incidents_count += 1
        
        # Night factor: If reported time is between 20:00 and 05:00
        try:
            time_parts = incident.time.split(':')
            hour = int(time_parts[0])
            if hour >= 20 or hour <= 5:
                night_factor_count += 1
        except (ValueError, IndexError):
            pass

    score += recent_incidents_count * 3
    score += night_factor_count * 2
    score += total_severity_weight

    label = "Safe"
    if score >= 10:
        label = "Dangerous"
    elif score >= 5:
        label = "Moderate"
        
    return score, label

def get_ai_response(lat, lng, incidents, danger_score, safety_label):
    """
    Generate contextual AI response based on danger score and incidents.
    """
    if not incidents:
        return f"This area in Hyderabad is currently rated as **{safety_label}** with a danger score of **{danger_score}**. No recent incidents have been reported in this vicinity."

    types = [inc.incident_type for inc in incidents]
    type_counts = {t: types.count(t) for t in set(types)}
    most_common = max(type_counts, key=type_counts.get)
    
    response = f"This area in Hyderabad has a **{safety_label}** risk rating (Score: {danger_score}). "
    response += f"The primary concern here is **{most_common}** reports. "
    
    night_incidents = 0
    for inc in incidents:
        try:
            hour = int(inc.time.split(':')[0])
            if hour >= 20 or hour <= 5:
                night_incidents += 1
        except:
            pass
            
    if night_incidents > 0:
        response += f"There's a notable pattern of incidents occurring at night. "
        
    response += "We recommend staying vigilant and using well-lit paths if traveling through this area."
    
    return response
