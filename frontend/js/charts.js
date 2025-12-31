/**
 * TrueMass Chart Configuration
 * Premium Chart.js configurations for all visualizations
 */

// Chart.js global configuration
Chart.defaults.color = '#9ca3af';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.08)';
Chart.defaults.font.family = "'Inter', sans-serif";

// Color palette
const chartColors = {
    primary: '#10b981',
    secondary: '#3b82f6',
    accent: '#8b5cf6',
    warning: '#f59e0b',
    danger: '#ef4444',
    info: '#6366f1',
    muted: '#6b7280',

    // With opacity
    primaryAlpha: 'rgba(16, 185, 129, 0.2)',
    secondaryAlpha: 'rgba(59, 130, 246, 0.2)',
    accentAlpha: 'rgba(139, 92, 246, 0.2)',
    warningAlpha: 'rgba(245, 158, 11, 0.2)',
    dangerAlpha: 'rgba(239, 68, 68, 0.2)',

    // Gradients
    getGradient: (ctx, color1, color2) => {
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, color1);
        gradient.addColorStop(1, color2);
        return gradient;
    }
};

// Mass Balance Models colors
const mbColors = {
    smb: { bg: 'rgba(16, 185, 129, 0.8)', border: '#10b981' },
    amb: { bg: 'rgba(59, 130, 246, 0.8)', border: '#3b82f6' },
    ambd: { bg: 'rgba(245, 158, 11, 0.8)', border: '#f59e0b' },
    rmb: { bg: 'rgba(139, 92, 246, 0.8)', border: '#8b5cf6' },
    rmbd: { bg: 'rgba(239, 68, 68, 0.8)', border: '#ef4444' }
};

/**
 * Create Mass Balance Comparison Bar Chart
 */
function createMassBalanceChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    // Destroy existing chart
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['SMB', 'AMB', 'AMBD', 'RMB', 'RMBD'],
            datasets: [{
                label: 'Mass Balance Values',
                data: [data.smb || 0, data.amb || 0, data.ambd || 0, data.rmb || 0, data.rmbd || 0],
                backgroundColor: [
                    mbColors.smb.bg,
                    mbColors.amb.bg,
                    mbColors.ambd.bg,
                    mbColors.rmb.bg,
                    mbColors.rmbd.bg
                ],
                borderColor: [
                    mbColors.smb.border,
                    mbColors.amb.border,
                    mbColors.ambd.border,
                    mbColors.rmb.border,
                    mbColors.rmbd.border
                ],
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    titleColor: '#f9fafb',
                    bodyColor: '#9ca3af',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                    displayColors: false,
                    callbacks: {
                        label: function (context) {
                            return `${context.raw.toFixed(2)}%`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 110,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        callback: value => value + '%'
                    }
                },
                x: {
                    grid: { display: false }
                }
            },
            animation: {
                duration: 1000,
                easing: 'easeOutQuart'
            }
        }
    });
}

/**
 * Create Performance Radar Chart
 */
function createPerformanceRadar(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['SMB Recovery', 'AMB Accuracy', 'Low AMBD', 'RMB Stability', 'Low RMBD'],
            datasets: [{
                label: 'Current Performance',
                data: [
                    Math.min(data.smb || 0, 100),
                    Math.min(data.amb || 0, 100),
                    Math.max(0, 100 - (data.ambd || 0) * 5),
                    Math.min(data.rmb || 0, 100),
                    Math.max(0, 100 - (data.rmbd || 0) * 5)
                ],
                fill: true,
                backgroundColor: 'rgba(16, 185, 129, 0.2)',
                borderColor: chartColors.primary,
                pointBackgroundColor: chartColors.primary,
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: chartColors.primary,
                borderWidth: 2
            }, {
                label: 'Target (98%)',
                data: [98, 98, 98, 98, 98],
                fill: false,
                borderColor: 'rgba(255, 255, 255, 0.3)',
                borderDash: [5, 5],
                pointRadius: 0,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                }
            },
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 25,
                        backdropColor: 'transparent'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    angleLines: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    pointLabels: {
                        font: { size: 11 }
                    }
                }
            },
            animation: {
                duration: 1000
            }
        }
    });
}

/**
 * Create Status Distribution Doughnut Chart
 */
function createStatusDistribution(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    const passCount = data.pass || 0;
    const warningCount = data.warning || 0;
    const failCount = data.fail || 0;
    const total = passCount + warningCount + failCount;

    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Pass', 'Warning', 'Fail'],
            datasets: [{
                data: [passCount, warningCount, failCount],
                backgroundColor: [
                    chartColors.primary,
                    chartColors.warning,
                    chartColors.danger
                ],
                borderColor: 'rgba(17, 24, 39, 1)',
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '70%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    callbacks: {
                        label: function (context) {
                            const percentage = total > 0 ? ((context.raw / total) * 100).toFixed(1) : 0;
                            return `${context.label}: ${context.raw} (${percentage}%)`;
                        }
                    }
                }
            },
            animation: {
                animateRotate: true,
                animateScale: true
            }
        },
        plugins: [{
            id: 'centerText',
            afterDraw: function (chart) {
                const width = chart.width;
                const height = chart.height;
                const ctx = chart.ctx;

                ctx.restore();
                ctx.font = 'bold 24px Inter';
                ctx.fillStyle = '#f9fafb';
                ctx.textBaseline = 'middle';
                ctx.textAlign = 'center';
                ctx.fillText(total.toString(), width / 2, height / 2 - 10);

                ctx.font = '12px Inter';
                ctx.fillStyle = '#9ca3af';
                ctx.fillText('Total Analyses', width / 2, height / 2 + 15);
                ctx.save();
            }
        }]
    });
}

/**
 * Create Score Trend Line Chart
 */
function createScoreTrendChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    // Generate labels for studies
    const labels = data.map((_, i) => `Study ${i + 1}`);
    const scores = data.map(d => d.score || d.overall_score || 0);

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Performance Score',
                data: scores,
                fill: true,
                backgroundColor: (context) => {
                    const ctx = context.chart.ctx;
                    const gradient = ctx.createLinearGradient(0, 0, 0, 250);
                    gradient.addColorStop(0, 'rgba(16, 185, 129, 0.3)');
                    gradient.addColorStop(1, 'rgba(16, 185, 129, 0)');
                    return gradient;
                },
                borderColor: chartColors.primary,
                borderWidth: 3,
                tension: 0.4,
                pointBackgroundColor: chartColors.primary,
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 8
            }, {
                label: 'Target',
                data: labels.map(() => 90),
                borderColor: 'rgba(255, 255, 255, 0.3)',
                borderDash: [5, 5],
                borderWidth: 1,
                pointRadius: 0,
                fill: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    callbacks: {
                        label: function (context) {
                            return `Score: ${context.raw.toFixed(1)}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    min: 0,
                    max: 100,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    }
                },
                x: {
                    grid: { display: false }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            },
            animation: {
                duration: 1000
            }
        }
    });
}

/**
 * Create Condition Comparison Bar Chart
 */
function createConditionComparisonChart(canvasId, conditions) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    const labels = conditions.map(c => c.name || c.stress_condition);
    const smbData = conditions.map(c => c.smb || c.smb_value || 0);
    const ambData = conditions.map(c => c.amb || c.amb_value || 0);

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'SMB (%)',
                    data: smbData,
                    backgroundColor: mbColors.smb.bg,
                    borderColor: mbColors.smb.border,
                    borderWidth: 2,
                    borderRadius: 6
                },
                {
                    label: 'AMB (%)',
                    data: ambData,
                    backgroundColor: mbColors.amb.bg,
                    borderColor: mbColors.amb.border,
                    borderWidth: 2,
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 15
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 110,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        callback: value => value + '%'
                    }
                },
                x: {
                    grid: { display: false },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45
                    }
                }
            }
        }
    });
}

/**
 * Create Degradant Distribution Pie Chart
 */
function createDegradantPieChart(canvasId, degradants) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    const labels = degradants.map(d => d.name);
    const data = degradants.map(d => d.percent);
    const colors = [
        chartColors.primary,
        chartColors.secondary,
        chartColors.accent,
        chartColors.warning,
        chartColors.info,
        chartColors.danger
    ];

    return new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors.slice(0, degradants.length),
                borderColor: 'rgba(17, 24, 39, 1)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        usePointStyle: true,
                        padding: 15,
                        font: { size: 11 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return `${context.label}: ${context.raw.toFixed(2)}%`;
                        }
                    }
                }
            }
        }
    });
}

/**
 * Update all dashboard charts with new data
 */
function updateDashboardCharts(dashboardData, analysisResults = []) {
    // Calculate average mass balance values
    const avgMB = {
        smb: 0, amb: 0, ambd: 0, rmb: 0, rmbd: 0
    };

    if (analysisResults.length > 0) {
        analysisResults.forEach(r => {
            avgMB.smb += r.smb_value || 0;
            avgMB.amb += r.amb_value || 0;
            avgMB.ambd += r.ambd_value || 0;
            avgMB.rmb += r.rmb_value || 0;
            avgMB.rmbd += r.rmbd_value || 0;
        });

        Object.keys(avgMB).forEach(key => {
            avgMB[key] = avgMB[key] / analysisResults.length;
        });
    }

    // Create/update charts
    createMassBalanceChart('massBalanceChart', avgMB);
    createPerformanceRadar('performanceRadar', avgMB);
    createStatusDistribution('statusDistribution', dashboardData.status_distribution || {});

    // Create score trend from recent analyses
    const trendData = (dashboardData.recent_analyses || []).map(a => ({
        score: a.overall_score || 0
    })).reverse();

    if (trendData.length > 0) {
        createScoreTrendChart('scoreTrend', trendData);
    }
}

// Export functions
if (typeof window !== 'undefined') {
    window.chartUtils = {
        createMassBalanceChart,
        createPerformanceRadar,
        createStatusDistribution,
        createScoreTrendChart,
        createConditionComparisonChart,
        createDegradantPieChart,
        updateDashboardCharts,
        chartColors,
        mbColors
    };
}
