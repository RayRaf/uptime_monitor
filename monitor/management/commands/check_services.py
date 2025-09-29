from django.core.management.base import BaseCommand
from monitor.models import Service, Check
import requests
import time

class Command(BaseCommand):
    help = 'Check all services for uptime'

    def handle(self, *args, **options):
        services = Service.objects.all()
        for service in services:
            try:
                start = time.time()
                response = requests.get(service.url, timeout=10)
                end = time.time()
                response_time = end - start
                status = response.status_code == 200
            except:
                status = False
                response_time = None
            Check.objects.create(service=service, status=status, response_time=response_time)
            self.stdout.write(f'Checked {service.name}: {"Up" if status else "Down"}')