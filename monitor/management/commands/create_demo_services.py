from django.core.management.base import BaseCommand
from monitor.models import Service
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Create demo services'

    def handle(self, *args, **options):
        user = User.objects.filter(username='admin').first()
        if not user:
            user = User.objects.create_superuser('admin', 'admin@example.com', 'password')
        services = [
            {'name': 'Google', 'url': 'https://www.google.com', 'description': 'Search engine'},
            {'name': 'GitHub', 'url': 'https://github.com', 'description': 'Code hosting'},
            {'name': 'Stack Overflow', 'url': 'https://stackoverflow.com', 'description': 'Q&A site'},
        ]
        for s in services:
            Service.objects.get_or_create(name=s['name'], defaults={'url': s['url'], 'description': s['description'], 'created_by': user})
        self.stdout.write('Demo services created')