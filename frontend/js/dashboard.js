/**
 * TrueMass Dashboard Controller
 * Handles dashboard initialization, data loading, and UI interactions
 */

// Dashboard state
let dashboardData = null;
let studiesData = [];
let analysisResults = [];

/**
 * Initialize the dashboard
 */
async function initDashboard() {
    console.log('🚀 Initializing TrueMass Dashboard...');

    try {
        // Load all dashboard data
        await refreshDashboard();

        // Set up event listeners
        setupEventListeners();

        console.log('✅ Dashboard initialized successfully');
    } catch (error) {
        console.error('Failed to initialize dashboard:', error);
        showNotification('Failed to load dashboard data', 'error');
    }
}

/**
 * Refresh all dashboard data
 */
async function refreshDashboard() {
    showLoading(true);

    try {
        // Fetch dashboard stats
        dashboardData = await api.getDashboardStats();

        // Fetch studies
        studiesData = await api.getStudies();

        // Collect all analysis results
        analysisResults = [];
        for (const study of studiesData.slice(0, 5)) {
            try {
                const results = await api.getStudyResults(study.id);
                analysisResults.push(...results);
            } catch (e) {
                // No results for this study
            }
        }

        // Update UI
        updateStatCards();
        updateMassBalanceGrid();
        updateRecentAnalyses();
        updateRecommendations();
        updateStudiesCount();

        // Update charts
        if (typeof window.chartUtils !== 'undefined') {
            window.chartUtils.updateDashboardCharts(dashboardData, analysisResults);
        }

    } catch (error) {
        console.error('Error refreshing dashboard:', error);
        showNotification('Error refreshing data', 'error');
    } finally {
        showLoading(false);
    }
}

/**
 * Update statistics cards
 */
function updateStatCards() {
    if (!dashboardData) return;

    document.getElementById('total-studies').textContent = dashboardData.total_studies || 0;
    document.getElementById('total-samples').textContent = dashboardData.total_samples || 0;
    document.getElementById('avg-score').textContent = (dashboardData.average_score || 0).toFixed(1);

    // Calculate issues count (warnings + fails)
    const statusDist = dashboardData.status_distribution || {};
    const issues = (statusDist.warning || 0) + (statusDist.fail || 0);
    document.getElementById('issues-count').textContent = issues;
}

/**
 * Update mass balance overview grid
 */
function updateMassBalanceGrid() {
    const grid = document.getElementById('mass-balance-grid');
    if (!grid) return;

    // Calculate averages from analysis results
    const avgMB = calculateAverageMB(analysisResults);

    const models = [
        { key: 'smb', name: 'SMB', fullName: 'Simple Mass Balance', isDeficiency: false },
        { key: 'amb', name: 'AMB', fullName: 'Absolute Mass Balance', isDeficiency: false },
        { key: 'ambd', name: 'AMBD', fullName: 'Absolute MB Deficiency', isDeficiency: true },
        { key: 'rmb', name: 'RMB', fullName: 'Relative Mass Balance', isDeficiency: false },
        { key: 'rmbd', name: 'RMBD', fullName: 'Relative MB Deficiency', isDeficiency: true }
    ];

    grid.innerHTML = models.map(model => {
        const value = avgMB[model.key] || 0;
        const status = getStatus(value, model.isDeficiency);

        return `
            <div class="mb-item ${status}" data-tooltip="${model.fullName}">
                <div class="mb-label">${model.name}</div>
                <div class="mb-value">${value.toFixed(1)}%</div>
                <div class="mb-status ${status}">${status.toUpperCase()}</div>
            </div>
        `;
    }).join('');
}

/**
 * Calculate average mass balance values
 */
function calculateAverageMB(results) {
    if (!results || results.length === 0) {
        return { smb: 0, amb: 0, ambd: 0, rmb: 0, rmbd: 0 };
    }

    const sum = { smb: 0, amb: 0, ambd: 0, rmb: 0, rmbd: 0 };

    results.forEach(r => {
        sum.smb += r.smb_value || 0;
        sum.amb += r.amb_value || 0;
        sum.ambd += r.ambd_value || 0;
        sum.rmb += r.rmb_value || 0;
        sum.rmbd += r.rmbd_value || 0;
    });

    const count = results.length;
    return {
        smb: sum.smb / count,
        amb: sum.amb / count,
        ambd: sum.ambd / count,
        rmb: sum.rmb / count,
        rmbd: sum.rmbd / count
    };
}

/**
 * Determine validation status
 */
function getStatus(value, isDeficiency = false) {
    if (isDeficiency) {
        if (value <= 2) return 'pass';
        if (value <= 5) return 'warning';
        return 'fail';
    } else {
        if (value >= 98) return 'pass';
        if (value >= 95) return 'warning';
        return 'fail';
    }
}

/**
 * Update recent analyses table
 */
function updateRecentAnalyses() {
    const tbody = document.getElementById('recent-analyses');
    if (!tbody || !dashboardData) return;

    const recentAnalyses = dashboardData.recent_analyses || [];

    if (recentAnalyses.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" style="text-align: center; color: var(--text-muted);">
                    No analyses yet. Create a study to get started.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = recentAnalyses.map(analysis => `
        <tr onclick="viewStudy(${analysis.study_id})" style="cursor: pointer;">
            <td>
                <strong>${analysis.study_name || 'Unknown Study'}</strong>
            </td>
            <td style="color: var(--text-accent);">${analysis.api_name || '-'}</td>
            <td>
                <strong style="color: ${getScoreColor(analysis.overall_score)}">
                    ${(analysis.overall_score || 0).toFixed(1)}
                </strong>
            </td>
            <td>
                <span class="badge badge-${analysis.status || 'info'}">
                    ${(analysis.status || 'pending').toUpperCase()}
                </span>
            </td>
        </tr>
    `).join('');
}

/**
 * Get color for score value
 */
function getScoreColor(score) {
    if (score >= 90) return 'var(--success)';
    if (score >= 80) return 'var(--warning)';
    return 'var(--danger)';
}

/**
 * Update recommendations panel
 */
async function updateRecommendations() {
    const container = document.getElementById('recommendations-list');
    if (!container) return;

    // Get recommendations from the first few studies
    let allRecommendations = [];

    for (const study of studiesData.slice(0, 3)) {
        try {
            const recsData = await api.getRecommendations(study.id);
            allRecommendations.push(...(recsData.recommendations || []));
        } catch (e) {
            // No recommendations
        }
    }

    // Take top 4 recommendations
    const topRecs = allRecommendations.slice(0, 4);

    if (topRecs.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; color: var(--text-muted); padding: var(--space-xl);">
                <i class="fas fa-check-circle" style="font-size: 2rem; margin-bottom: var(--space-md);"></i>
                <p>No issues detected. All studies performing well.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = topRecs.map(rec => `
        <div class="recommendation-item ${rec.priority}">
            <div class="rec-icon">
                <i class="fas ${getRecIcon(rec.priority)}"></i>
            </div>
            <div class="rec-content">
                <h4>${rec.issue || 'Issue'}</h4>
                <p>${rec.recommendation || ''}</p>
                <div class="rec-category">${rec.category || 'General'}</div>
            </div>
        </div>
    `).join('');
}

/**
 * Get icon for recommendation priority
 */
function getRecIcon(priority) {
    switch (priority) {
        case 'critical': return 'fa-exclamation-circle';
        case 'high': return 'fa-exclamation-triangle';
        case 'medium': return 'fa-info-circle';
        case 'low': return 'fa-lightbulb';
        default: return 'fa-check-circle';
    }
}

/**
 * Update studies count badge in sidebar
 */
function updateStudiesCount() {
    const badge = document.getElementById('studies-count');
    if (badge) {
        badge.textContent = studiesData.length;
    }
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Close modals on overlay click
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                overlay.classList.remove('active');
            }
        });
    });

    // Escape key to close modals
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay.active').forEach(modal => {
                modal.classList.remove('active');
            });
        }
    });
}

// ==================== Modal Functions ====================

/**
 * Open new study modal
 */
function openNewStudyModal() {
    document.getElementById('new-study-modal').classList.add('active');
    document.getElementById('study-name').focus();
}

/**
 * Run quick analysis (open calculator modal)
 */
function runQuickAnalysis() {
    document.getElementById('quick-calc-modal').classList.add('active');
    document.getElementById('calc-final-api').focus();
}

/**
 * Close modal by ID
 */
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

/**
 * Create a new study
 */
async function createStudy() {
    const name = document.getElementById('study-name').value.trim();
    const apiName = document.getElementById('api-name').value.trim();
    const description = document.getElementById('study-description').value.trim();
    const analyst = document.getElementById('analyst-name').value.trim();

    if (!name || !apiName) {
        showNotification('Please fill in required fields', 'warning');
        return;
    }

    try {
        await api.createStudy({ name, api_name: apiName, description, analyst });
        showNotification('Study created successfully!', 'success');
        closeModal('new-study-modal');

        // Clear form
        document.getElementById('new-study-form').reset();

        // Refresh dashboard
        await refreshDashboard();
    } catch (error) {
        showNotification('Failed to create study: ' + error.message, 'error');
    }
}

/**
 * Quick calculate mass balance
 */
async function calculateQuick() {
    const initialApi = parseFloat(document.getElementById('calc-initial-api').value) || 100;
    const finalApi = parseFloat(document.getElementById('calc-final-api').value);
    const degradants = parseFloat(document.getElementById('calc-degradants').value);
    const recovered = document.getElementById('calc-recovered').value;

    if (isNaN(finalApi) || isNaN(degradants)) {
        showNotification('Please enter valid numbers', 'warning');
        return;
    }

    try {
        const result = await api.calculate({
            initialApi,
            finalApi,
            totalDegradants: degradants,
            recoveredMass: recovered ? parseFloat(recovered) : null
        });

        // Display results
        const resultsContainer = document.getElementById('calc-results');
        const gridContainer = document.getElementById('calc-mb-grid');

        resultsContainer.style.display = 'block';

        const models = [
            { key: 'smb', name: 'SMB', isDeficiency: false },
            { key: 'amb', name: 'AMB', isDeficiency: false },
            { key: 'ambd', name: 'AMBD', isDeficiency: true },
            { key: 'rmb', name: 'RMB', isDeficiency: false },
            { key: 'rmbd', name: 'RMBD', isDeficiency: true }
        ];

        gridContainer.innerHTML = models.map(model => {
            const value = result[model.key] || 0;
            const status = result.validation?.[model.key] || getStatus(value, model.isDeficiency);

            return `
                <div class="mb-item ${status}">
                    <div class="mb-label">${model.name}</div>
                    <div class="mb-value">${value.toFixed(2)}%</div>
                    <div class="mb-status ${status}">${status.toUpperCase()}</div>
                </div>
            `;
        }).join('');

    } catch (error) {
        showNotification('Calculation failed: ' + error.message, 'error');
    }
}

/**
 * Navigate to study details
 */
function viewStudy(studyId) {
    window.location.href = `/analysis?study=${studyId}`;
}

// ==================== Utility Functions ====================

/**
 * Show/hide loading state
 */
function showLoading(show) {
    // Could add a loading overlay here
    document.body.style.cursor = show ? 'wait' : 'default';
}

/**
 * Show notification toast
 */
function showNotification(message, type = 'info') {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `notification-toast ${type}`;
    toast.innerHTML = `
        <i class="fas ${getNotificationIcon(type)}"></i>
        <span>${message}</span>
    `;

    // Add styles
    Object.assign(toast.style, {
        position: 'fixed',
        bottom: '20px',
        right: '20px',
        background: type === 'success' ? 'var(--success)' :
            type === 'error' ? 'var(--danger)' :
                type === 'warning' ? 'var(--warning)' : 'var(--info)',
        color: 'white',
        padding: '12px 20px',
        borderRadius: 'var(--radius-md)',
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        boxShadow: 'var(--shadow-lg)',
        zIndex: '9999',
        animation: 'slideUp 0.3s ease',
        fontWeight: '500'
    });

    document.body.appendChild(toast);

    // Remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function getNotificationIcon(type) {
    switch (type) {
        case 'success': return 'fa-check-circle';
        case 'error': return 'fa-times-circle';
        case 'warning': return 'fa-exclamation-triangle';
        default: return 'fa-info-circle';
    }
}

// Add fadeOut animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; transform: translateY(0); }
        to { opacity: 0; transform: translateY(10px); }
    }
`;
document.head.appendChild(style);

// ==================== Initialize ====================
document.addEventListener('DOMContentLoaded', initDashboard);
