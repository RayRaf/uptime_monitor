from django.db import models
from django.contrib.auth.models import User
from urllib.parse import urlparse

class Service(models.Model):
    name = models.CharField(max_length=100)
    url = models.URLField()
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    def get_favicon_url(self):
        """Возвращает URL favicon для сервиса"""
        parsed_url = urlparse(self.url)
        return f"{parsed_url.scheme}://{parsed_url.netloc}/favicon.ico"
    
    def get_uptime_percentage(self):
        """Вычисляет процент uptime за все время наблюдения"""
        total_checks = self.check_set.count()
        if total_checks == 0:
            return None
        
        successful_checks = self.check_set.filter(status=True).count()
        return round((successful_checks / total_checks) * 100, 2)
    
    def get_latest_status(self):
        """Возвращает статус последней проверки"""
        latest_check = self.check_set.order_by('-timestamp').first()
        return latest_check.status if latest_check else None

class Check(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField()  # True for up, False for down
    response_time = models.FloatField(null=True, blank=True)  # in seconds

    def __str__(self):
        return f"{self.service.name} - {self.timestamp} - {'Up' if self.status else 'Down'}"
