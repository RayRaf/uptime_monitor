from django.core.management.base import BaseCommand
from monitor.checker import run_single_check_cycle

class Command(BaseCommand):
    help = 'Check all services for uptime'

    def handle(self, *args, **options):
        run_single_check_cycle()
        self.stdout.write('Check cycle completed')