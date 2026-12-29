document.addEventListener('DOMContentLoaded', () => {
    const riskCanvas = document.getElementById('riskDistributionChart');
    
    if (riskCanvas) {
        fetch('/api/risk-distribution')
            .then(res => res.json())
            .then(data => {
                const ctx = riskCanvas.getContext('2d');
                
                const hasData = data.values.some(v => v > 0);
                const values = hasData ? data.values : [1, 1, 1]; 
                const labels = data.labels;
                const colors = hasData 
                    ? ['#10b981', '#f59e0b', '#ef4444']
                    : ['#3a506b', '#3a506b', '#3a506b']; 
                
                new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: labels,
                        datasets: [{
                            data: values,
                            backgroundColor: colors,
                            borderWidth: 2,
                            borderColor: '#1c2541',
                            hoverOffset: 4
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: {
                                    color: '#ffffff',
                                    font: {
                                        family: 'Inter',
                                        size: 11
                                    },
                                    padding: 15
                                }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        if (!hasData) {
                                            return 'No clinical data logged';
                                        }
                                        const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                        const val = context.raw;
                                        const pct = ((val / total) * 100).toFixed(1);
                                        return `${context.label}: ${val} patients (${pct}%)`;
                                    }
                                }
                            }
                        },
                        cutout: '65%'
                    }
                });
            })
            .catch(err => console.error('Failed to initialize Chart.js visuals:', err));
    }

    const trendCanvas = document.getElementById('admissionTrendChart');
    if (trendCanvas) {
        const ctx = trendCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Pre-Op Screenings',
                    data: [120, 150, 180, 220, 190, 240],
                    borderColor: '#00b4d8',
                    backgroundColor: 'rgba(0, 180, 216, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 3,
                    pointBackgroundColor: '#ffffff',
                    pointHoverRadius: 7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: '#a5b4fc', font: { family: 'Inter', size: 10 } }
                    },
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#a5b4fc', font: { family: 'Inter', size: 10 } }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
});
