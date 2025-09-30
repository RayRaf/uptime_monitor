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
    
    # Get latest check for current status display
    latest_check = Check.objects.filter(service=service).order_by('-timestamp').first()
    
    # Get chart parameters
    period = request.GET.get('period', 'hours')  # hours, days, custom
    days = int(request.GET.get('days', 1))  # for custom period
    
    chart_data = []
    has_checks = Check.objects.filter(service=service).exists()
    
    if has_checks:
        now = timezone.now()
        
        if period == 'hours':
            # Last 24 hours, hourly data
            start_time = now - timedelta(hours=24)
            for hour in range(24):
                period_start = start_time + timedelta(hours=hour)
                period_end = period_start + timedelta(hours=1)
                checks_in_period = Check.objects.filter(
                    service=service, 
                    timestamp__range=(period_start, period_end)
                )
                if checks_in_period.exists():
                    up_count = checks_in_period.filter(status=True).count()
                    total = checks_in_period.count()
                    uptime = (up_count / total) * 100
                else:
                    uptime = None  # No data
                
                chart_data.append({
                    'label': period_start.strftime('%H:00'),
                    'uptime': uptime,
                    'timestamp': period_start.isoformat(),
                    'checks_count': checks_in_period.count() if checks_in_period.exists() else 0
                })
                
        elif period == 'days':
            # Last 30 days, daily data
            start_time = now - timedelta(days=30)
            for day in range(30):
                period_start = start_time + timedelta(days=day)
                period_end = period_start + timedelta(days=1)
                checks_in_period = Check.objects.filter(
                    service=service, 
                    timestamp__range=(period_start, period_end)
                )
                if checks_in_period.exists():
                    up_count = checks_in_period.filter(status=True).count()
                    total = checks_in_period.count()
                    uptime = (up_count / total) * 100
                else:
                    uptime = None  # No data
                
                chart_data.append({
                    'label': period_start.strftime('%m-%d'),
                    'uptime': uptime,
                    'timestamp': period_start.isoformat(),
                    'checks_count': checks_in_period.count() if checks_in_period.exists() else 0
                })
                
        elif period == 'custom':
            # Custom period in days
            start_time = now - timedelta(days=days)
            periods_count = min(days, 30)  # Limit to 30 periods max
            period_duration = timedelta(days=days/periods_count)
            
            for i in range(periods_count):
                period_start = start_time + (period_duration * i)
                period_end = period_start + period_duration
                checks_in_period = Check.objects.filter(
                    service=service, 
                    timestamp__range=(period_start, period_end)
                )
                if checks_in_period.exists():
                    up_count = checks_in_period.filter(status=True).count()
                    total = checks_in_period.count()
                    uptime = (up_count / total) * 100
                else:
                    uptime = None  # No data
                
                chart_data.append({
                    'label': period_start.strftime('%m-%d'),
                    'uptime': uptime,
                    'timestamp': period_start.isoformat(),
                    'checks_count': checks_in_period.count() if checks_in_period.exists() else 0
                })

    return render(request, 'monitor/service_detail.html', {
        'service': service,
        'latest_check': latest_check,
        'chart_data': chart_data,
        'has_checks': has_checks,
        'current_period': period,
        'current_days': days
    })

@login_required
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id, created_by=request.user)
    
    if request.method == 'POST':
        service_name = service.name
        service.delete()
        messages.success(request, f'Сервис "{service_name}" успешно удален.')
        return redirect('dashboard')
    
    return render(request, 'monitor/delete_service.html', {'service': service})
