from django.apps import AppConfig
import logging

logger = logging.getLogger(__name__)


class MonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'monitor'
    verbose_name = 'Uptime Monitor'

    def ready(self):
        # Delayed import to avoid premature model import
        try:
            from .checker import start_internal_scheduler
            start_internal_scheduler()
        except Exception as e:
            logger.warning('Internal scheduler not started: %s', e)
