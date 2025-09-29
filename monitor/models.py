from django.db import models
from django.contrib.auth.models import User

class Service(models.Model):
    name = models.CharField(max_length=100)
    url = models.URLField()
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Check(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField()  # True for up, False for down
    response_time = models.FloatField(null=True, blank=True)  # in seconds

    def __str__(self):
        return f"{self.service.name} - {self.timestamp} - {'Up' if self.status else 'Down'}"
