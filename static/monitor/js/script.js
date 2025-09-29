// Custom JavaScript for Uptime Monitor

document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.error('Chart.js not loaded');
        return;
    } else {
        const chartCanvas = document.getElementById('uptimeChart');
        if (chartCanvas) {
            // Prefer json_script element for robust data embedding
            const jsonEl = document.getElementById('hourly-data-json');
            console.debug('[UptimeChart] json_script element found:', !!jsonEl);
            let rawJsonText = jsonEl ? jsonEl.textContent : chartCanvas.getAttribute('data-hourly-data');
            console.debug('[UptimeChart] raw json text length:', rawJsonText ? rawJsonText.length : 'null');
            const ctx = chartCanvas.getContext('2d');
            let rawData = [];
            try {
                rawData = JSON.parse(rawJsonText || '[]');
                console.debug('[UptimeChart] Parsed data length:', rawData.length, rawData);
            } catch (e) {
                console.error('Failed to parse hourly data', e);
            }
            if (!Array.isArray(rawData) || rawData.length === 0) {
                console.warn('No hourly data to display');
                // Show helper text inside container
                const helper = document.createElement('div');
                helper.textContent = 'Нет данных для графика (парсинг не удался или данных еще нет)';
                helper.style.padding = '1rem';
                helper.style.textAlign = 'center';
                helper.style.color = '#666';
                chartCanvas.replaceWith(helper);
                return;
            }
            // Show newest at right: data already in chronological order oldest->newest by hour variable
            const labels = rawData.map(d => d.hour_label || `${d.hour}:00`);
            const values = rawData.map(d => d.uptime);

            // Create custom external tooltip element
            let externalTooltipEl = document.getElementById('chartjs-external-tooltip');
            if (!externalTooltipEl) {
                externalTooltipEl = document.createElement('div');
                externalTooltipEl.id = 'chartjs-external-tooltip';
                externalTooltipEl.style.background = 'rgba(0,0,0,0.75)';
                externalTooltipEl.style.borderRadius = '4px';
                externalTooltipEl.style.color = '#fff';
                externalTooltipEl.style.padding = '6px 8px';
                externalTooltipEl.style.pointerEvents = 'none';
                externalTooltipEl.style.position = 'absolute';
                externalTooltipEl.style.transform = 'translate(-50%, -100%)';
                externalTooltipEl.style.transition = 'all .05s ease';
                externalTooltipEl.style.fontSize = '12px';
                chartCanvas.parentNode.style.position = 'relative';
                chartCanvas.parentNode.appendChild(externalTooltipEl);
            }

            let chart; // for reference in tooltip
            chart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels,
                    datasets: [{
                        label: 'Доступность (%)',
                        data: values,
                        borderColor: 'rgba(0, 123, 255, 1)',
                        backgroundColor: 'rgba(0, 123, 255, 0.15)',
                        borderWidth: 2,
                        tension: 0.25,
                        fill: true,
                        pointBackgroundColor: 'rgba(0, 123, 255, 1)',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        pointRadius: 3,
                        pointHoverRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            suggestedMax: 100,
                            title: { display: true, text: 'Доступность (%)' },
                            ticks: { callback: v => v + '%' }
                        },
                        x: {
                            title: { display: true, text: 'Час начала интервала' }
                        }
                    },
                    interaction: { mode: 'nearest', axis: 'x', intersect: false },
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            enabled: false,
                            external: ctxArg => {
                                const tooltip = ctxArg.tooltip;
                                if (!tooltip || tooltip.opacity === 0) {
                                    externalTooltipEl.style.opacity = 0;
                                    return;
                                }
                                const dataIndex = tooltip.dataPoints[0].dataIndex;
                                const pointData = rawData[dataIndex];
                                const uptime = values[dataIndex].toFixed(2);
                                const dt = pointData.start_iso ? new Date(pointData.start_iso) : null;
                                const timeLabel = dt ? dt.toLocaleString() : labels[dataIndex];
                                externalTooltipEl.innerHTML = `<strong>${timeLabel}</strong><br/>Доступность: ${uptime}%`;
                                const { offsetLeft: positionX, offsetTop: positionY } = chart.canvas;
                                externalTooltipEl.style.opacity = 1;
                                externalTooltipEl.style.left = positionX + tooltip.caretX + 'px';
                                externalTooltipEl.style.top = positionY + tooltip.caretY + 'px';
                            }
                        }
                    }
                }
            });

            // If all values identical, add a subtle baseline marker so user sees something
            const uniqueVals = Array.from(new Set(values.map(v => v.toFixed(2))));
            if (uniqueVals.length === 1) {
                console.debug('[UptimeChart] All values are the same:', uniqueVals[0]);
                // Add a thin horizontal line overlay via plugin
                const yVal = values[0];
                chart.options.plugins.annotation = chart.options.plugins.annotation || {};
                // Simple manual draw plugin
                const drawLine = {
                    id: 'flatLineHelper',
                    afterDraw(c) {
                        const yScale = c.scales.y;
                        const y = yScale.getPixelForValue(yVal);
                        const ctx2 = c.ctx;
                        ctx2.save();
                        ctx2.strokeStyle = 'rgba(200,0,0,0.4)';
                        ctx2.setLineDash([4,4]);
                        ctx2.beginPath();
                        ctx2.moveTo(c.chartArea.left, y);
                        ctx2.lineTo(c.chartArea.right, y);
                        ctx2.stroke();
                        ctx2.restore();
                    }
                };
                chart.config.plugins.push(drawLine);
                chart.update();
            }
        }
    }
    // Add loading indicators for forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Loading...';
            }
        });
    });
});