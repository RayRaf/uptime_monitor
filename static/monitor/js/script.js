// Custom JavaScript for Uptime Monitor

document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts if Chart.js is loaded
    if (typeof Chart !== 'undefined') {
        const chartCanvas = document.getElementById('uptimeChart');
        if (chartCanvas) {
            const ctx = chartCanvas.getContext('2d');
            const data = JSON.parse(chartCanvas.dataset.hourlyData || '[]');
            const labels = data.map(d => `Hour ${d.hour}`);
            const values = data.map(d => d.uptime);
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                            label: 'Доступность (%)',
                            data: values,
                            borderColor: 'rgba(0, 123, 255, 1)',
                            backgroundColor: 'rgba(0, 123, 255, 0.1)',
                            borderWidth: 2,
                            fill: true
                        }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            title: {
                                display: true,
                                text: 'Доступность (%)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Час'
                            }
                        }
                    },
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top'
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return context.parsed.y.toFixed(2) + '%';
                                }
                            }
                        }
                    }
                }
            });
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