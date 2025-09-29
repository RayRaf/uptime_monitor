import time
import logging
import threading
import os
from typing import Optional
from django.conf import settings

import requests
from django.utils import timezone
from prometheus_client import Counter, Histogram, Gauge

from .models import Service, Check

logger = logging.getLogger(__name__)

# Prometheus metrics (defined once here and reused)
service_checks_total = Counter('uptime_monitor_service_checks_total', 'Total number of service checks', ['service', 'status'])
service_response_time = Histogram('uptime_monitor_service_response_time_seconds', 'Response time for service checks', ['service'])
services_total = Gauge('uptime_monitor_services_total', 'Total number of monitored services')

def run_single_check_cycle():
    """Run one full pass of checks for all services."""
    services = Service.objects.all()
    services_total.set(len(services))
    if not services:
        logger.info("[checker] No services to check")
    for service in services:
        status = False
        response_time = None
        try:
            start = time.time()
            resp = requests.get(service.url, timeout=10)
            response_time = time.time() - start
            status = resp.status_code == 200
            label_status = 'up' if status else 'down'
            service_checks_total.labels(service=service.name, status=label_status).inc()
            if response_time is not None:
                service_response_time.labels(service=service.name).observe(response_time)
            logger.info("[checker] %s -> %s (%.3fs)", service.name, label_status.upper(), response_time or -1)
        except Exception as e:  # broad but logged
            logger.warning("[checker] %s exception: %s", service.name, e)
            service_checks_total.labels(service=service.name, status='down').inc()
        finally:
            Check.objects.create(service=service, status=status, response_time=response_time)

def _scheduler_loop(interval_seconds: int, stop_event: threading.Event):
    logger.info("[checker] Internal scheduler started (interval=%ss)", interval_seconds)
    while not stop_event.is_set():
        started = timezone.now()
        try:
            run_single_check_cycle()
        except Exception as e:  # Catch all to avoid thread dying silently
            logger.error("[checker] Unhandled error in cycle: %s", e)
        # Sleep remaining time of interval
        elapsed = (timezone.now() - started).total_seconds()
        to_sleep = max(1, interval_seconds - elapsed)
        stop_event.wait(to_sleep)
    logger.info("[checker] Internal scheduler stopped")

_scheduler_thread: Optional[threading.Thread] = None
_stop_event: Optional[threading.Event] = None

def start_internal_scheduler():
    """Start background thread.

    Conditions to start:
    1. Explicit opt-in via ENABLE_INTERNAL_SCHEDULER=1
       OR implicit auto-enable when DEBUG=True (dev convenience) and not disabled by DISABLE_INTERNAL_SCHEDULER=1
    2. Only in the reloader child process (RUN_MAIN == 'true') to avoid double execution.
    """
    global _scheduler_thread, _stop_event

    run_main = os.environ.get('RUN_MAIN') == 'true'
    if not run_main:
        # Skip parent autoreload process
        return

    env_enabled = os.environ.get('ENABLE_INTERNAL_SCHEDULER') in {'1', 'true', 'True'}
    debug_auto = bool(getattr(settings, 'DEBUG', False)) and os.environ.get('DISABLE_INTERNAL_SCHEDULER') not in {'1', 'true', 'True'}

    if not (env_enabled or debug_auto):
        return

    if _scheduler_thread and _scheduler_thread.is_alive():
        return

    interval = int(os.environ.get('CHECK_INTERVAL_SECONDS', '300'))
    mode = 'ENV' if env_enabled else 'DEBUG-AUTO'
    logger.info('[checker] Starting internal scheduler (mode=%s, interval=%ss)', mode, interval)
    _stop_event = threading.Event()
    _scheduler_thread = threading.Thread(
        target=_scheduler_loop,
        args=(interval, _stop_event),
        name='uptime-monitor-scheduler',
        daemon=True
    )
    _scheduler_thread.start()

def stop_internal_scheduler():  # Not currently wired, but useful for tests
    global _stop_event
    if _stop_event:
        _stop_event.set()