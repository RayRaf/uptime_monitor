// Custom JavaScript for Uptime Monitor

document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.error('Chart.js not loaded');
        return;
    }
    
    const chartCanvas = document.getElementById('uptimeChart');
    if (chartCanvas) {
        // Get data from JSON script element
        const jsonEl = document.getElementById('chart-data-json');
        console.debug('[UptimeChart] json_script element found:', !!jsonEl);
        
        let rawJsonText = jsonEl ? jsonEl.textContent : '[]';
        console.debug('[UptimeChart] raw json text length:', rawJsonText ? rawJsonText.length : 'null');
        
        const ctx = chartCanvas.getContext('2d');
        let rawData = [];
        
        try {
            rawData = JSON.parse(rawJsonText || '[]');
            console.debug('[UptimeChart] Parsed data length:', rawData.length, rawData);
        } catch (e) {
            console.error('Failed to parse chart data', e);
        }
        
        if (!Array.isArray(rawData) || rawData.length === 0) {
            console.warn('No chart data to display');
            const helper = document.createElement('div');
            helper.className = 'no-data-message';
            helper.innerHTML = '<i class="bi bi-graph-up" style="font-size: 3rem; color: #ccc;"></i><p class="mt-3 text-muted">Нет данных для диаграммы</p>';
            chartCanvas.replaceWith(helper);
            return;
        }
        
        // Prepare chart data
        const labels = rawData.map(d => d.label);
        const values = rawData.map(d => d.uptime !== null ? d.uptime : 0);
        const hasDataFlags = rawData.map(d => d.uptime !== null);
        
        // Create colors based on uptime values
        const backgroundColors = values.map((value, index) => {
            if (!hasDataFlags[index]) return 'rgba(200, 200, 200, 0.5)'; // No data - gray
            if (value >= 95) return 'rgba(40, 167, 69, 0.8)'; // High uptime - green
            if (value >= 80) return 'rgba(255, 193, 7, 0.8)'; // Medium uptime - yellow
            return 'rgba(220, 53, 69, 0.8)'; // Low uptime - red
        });
        
        const borderColors = values.map((value, index) => {
            if (!hasDataFlags[index]) return 'rgba(200, 200, 200, 1)';
            if (value >= 95) return 'rgba(40, 167, 69, 1)';
            if (value >= 80) return 'rgba(255, 193, 7, 1)';
            return 'rgba(220, 53, 69, 1)';
        });

        // Create custom tooltip element
        let externalTooltipEl = document.getElementById('chartjs-external-tooltip');
        if (!externalTooltipEl) {
            externalTooltipEl = document.createElement('div');
            externalTooltipEl.id = 'chartjs-external-tooltip';
            externalTooltipEl.style.background = 'rgba(0,0,0,0.8)';
            externalTooltipEl.style.borderRadius = '6px';
            externalTooltipEl.style.color = '#fff';
            externalTooltipEl.style.padding = '10px 12px';
            externalTooltipEl.style.pointerEvents = 'none';
            externalTooltipEl.style.position = 'absolute';
            externalTooltipEl.style.transform = 'translate(-50%, -100%)';
            externalTooltipEl.style.transition = 'all .1s ease';
            externalTooltipEl.style.fontSize = '14px';
            externalTooltipEl.style.zIndex = '1000';
            chartCanvas.parentNode.style.position = 'relative';
            chartCanvas.parentNode.appendChild(externalTooltipEl);
        }

        // Create the chart
        const chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [{
                    label: 'Доступность (%)',
                    data: values,
                    backgroundColor: backgroundColors,
                    borderColor: borderColors,
                    borderWidth: 2,
                    borderRadius: 4,
                    borderSkipped: false,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        enabled: false,
                        external: function(context) {
                            const tooltip = context.tooltip;
                            if (!tooltip || tooltip.opacity === 0) {
                                externalTooltipEl.style.opacity = 0;
                                return;
                            }
                            
                            const dataIndex = tooltip.dataPoints[0].dataIndex;
                            const pointData = rawData[dataIndex];
                            const uptime = pointData.uptime;
                            const checksCount = pointData.checks_count || 0;
                            
                            let content = `<strong>${pointData.label}</strong><br/>`;
                            if (uptime !== null) {
                                content += `Доступность: ${uptime.toFixed(1)}%<br/>`;
                                content += `Проверок: ${checksCount}`;
                            } else {
                                content += `Нет данных`;
                            }
                            
                            externalTooltipEl.innerHTML = content;
                            
                            const { offsetLeft: positionX, offsetTop: positionY } = chart.canvas;
                            externalTooltipEl.style.opacity = 1;
                            externalTooltipEl.style.left = positionX + tooltip.caretX + 'px';
                            externalTooltipEl.style.top = positionY + tooltip.caretY - 10 + 'px';
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: { 
                            display: true, 
                            text: 'Доступность (%)',
                            font: { size: 14 }
                        },
                        ticks: { 
                            callback: function(value) {
                                return value + '%';
                            }
                        },
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    },
                    x: {
                        title: { 
                            display: true, 
                            text: 'Период времени',
                            font: { size: 14 }
                        },
                        grid: {
                            display: false
                        }
                    }
                },
                interaction: { 
                    mode: 'nearest', 
                    axis: 'x', 
                    intersect: false 
                },
                animation: {
                    duration: 1000,
                    easing: 'easeInOutQuart'
                }
            }
        });
    }
    
    // Add loading indicators for forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Загрузка...';
            }
        });
    });
});