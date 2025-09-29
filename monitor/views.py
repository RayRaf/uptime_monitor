from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Service, Check
from .forms import ServiceForm
import requests
from django.utils import timezone
from datetime import timedelta
import json

@login_required
def dashboard(request):
    services = Service.objects.filter(created_by=request.user)
    return render(request, 'monitor/dashboard.html', {'services': services})

@login_required
def add_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save(commit=False)
            service.created_by = request.user
            service.save()
            messages.success(request, 'Service added successfully.')
            return redirect('dashboard')
    else:
        form = ServiceForm()
    return render(request, 'monitor/add_service.html', {'form': form})

@login_required
def service_detail(request, service_id):
    service = get_object_or_404(Service, id=service_id, created_by=request.user)
    checks = Check.objects.filter(service=service).order_by('-timestamp')[:100]  # last 100 checks
    has_checks = checks.exists()
    # For chart, calculate uptime over time
    # Simple: last 24 hours, hourly uptime %
    now = timezone.now()
    past_24h = now - timedelta(hours=24)
    hourly_data = []
    for hour in range(24):
        start = past_24h + timedelta(hours=hour)
        end = start + timedelta(hours=1)
        checks_in_hour = Check.objects.filter(service=service, timestamp__range=(start, end))
        if checks_in_hour.exists():
            up_count = checks_in_hour.filter(status=True).count()
            total = checks_in_hour.count()
            uptime = (up_count / total) * 100
        else:
            uptime = 100  # assume up if no checks (can revisit logic later)
        hourly_data.append({
            'hour': hour,
            'uptime': uptime,
            'hour_label': start.strftime('%H:00'),  # local hour label
            'start_iso': start.isoformat()
        })
    # Pass Python list; template will serialize via json_script for robust embedding
    return render(request, 'monitor/service_detail.html', {
        'service': service,
        'checks': checks,
        'hourly_data': hourly_data,
        'has_checks': has_checks
    })
