from django.db import models

class Incident(models.Model):
    latitude = models.FloatField()
    longitude = models.FloatField()
    incident_type = models.CharField(max_length=50)
    time = models.CharField(max_length=20)  # User reported time (e.g., "14:30")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.incident_type} at {self.latitude}, {self.longitude}"
