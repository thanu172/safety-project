import os
import django
import random
from datetime import datetime, timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'safety_system_project.settings')
django.setup()

from safety.models import Incident

def populate_demo():
    print("Populating Hyderabad demo data...")
    Incident.objects.all().delete()

    # Areas in Hyderabad
    areas = [
        {"name": "Banjara Hills", "lat": 17.4126, "lng": 78.4423},
        {"name": "Jubilee Hills", "lat": 17.4299, "lng": 78.4127},
        {"name": "Gachibowli", "lat": 17.4401, "lng": 78.3489},
        {"name": "Hitech City", "lat": 17.4483, "lng": 78.3915},
        {"name": "Secunderabad", "lat": 17.4399, "lng": 78.4983},
        {"name": "Old City (Charminar)", "lat": 17.3616, "lng": 78.4747},
        {"name": "Ameerpet", "lat": 17.4375, "lng": 78.4482},
        {"name": "Uppal", "lat": 17.3984, "lng": 78.5583},
        {"name": "Miyapur", "lat": 17.4968, "lng": 78.3414},
        {"name": "Kukatpally", "lat": 17.4948, "lng": 78.3996}
    ]

    incident_types = ['theft', 'accident', 'harassment', 'murder', 'other']
    descriptions = {
        'theft': "Phone snatched near the bus stop.",
        'accident': "Major collision involving two-wheelers.",
        'harassment': "Reported case of verbal harassment in a crowded area.",
        'murder': "Unfortunate incident reported last night.",
        'other': "Suspicious activity reported in the neighborhood."
    }

    # Generate 50 random incidents
    for _ in range(50):
        area = random.choice(areas)
        # Add small random offset to lat/lng
        lat = area['lat'] + random.uniform(-0.015, 0.015)
        lng = area['lng'] + random.uniform(-0.015, 0.015)
        
        inc_type = random.choice(incident_types)
        desc = descriptions.get(inc_type, "Incident reported.")
        
        # Random time
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        time_str = f"{hour:02d}:{minute:02d}"
        
        # Random created_at within last 7 days
        days_ago = random.randint(0, 7)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        Incident.objects.create(
            latitude=lat,
            longitude=lng,
            incident_type=inc_type,
            time=time_str,
            description=desc,
            created_at=created_at
        )

    print(f"Successfully added {Incident.objects.count()} incidents for Hyderabad.")

if __name__ == '__main__':
    populate_demo()
