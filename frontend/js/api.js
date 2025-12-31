/**
 * TrueMass API Client
 * Handles all communication with the backend
 */

const API_BASE = '';  // Same origin

class TrueMassAPI {
    /**
     * Make a fetch request with error handling
     */
    async request(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };
        
        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(error.detail || `HTTP ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    }
    
    // ==================== Dashboard ====================
    
    async getDashboardStats() {
        return this.request('/api/dashboard/stats');
    }
    
    async getDashboardSummary() {
        return this.request('/api/dashboard/summary');
    }
    
    // ==================== Studies ====================
    
    async getStudies() {
        return this.request('/api/studies');
    }
    
    async getStudy(studyId) {
        return this.request(`/api/studies/${studyId}`);
    }
    
    async createStudy(data) {
        return this.request('/api/studies', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async updateStudyStatus(studyId, status) {
        return this.request(`/api/studies/${studyId}/status?status=${status}`, {
            method: 'PUT'
        });
    }
    
    // ==================== Samples ====================
    
    async getStudySamples(studyId) {
        return this.request(`/api/studies/${studyId}/samples`);
    }
    
    async getSample(sampleId) {
        return this.request(`/api/samples/${sampleId}`);
    }
    
    async createSample(data) {
        return this.request('/api/samples', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    // ==================== Analysis ====================
    
    async runAnalysis(studyId, sampleIds = null) {
        const data = { study_id: studyId };
        if (sampleIds) data.sample_ids = sampleIds;
        
        return this.request('/api/analyze', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async analyzeSample(sampleId) {
        return this.request(`/api/analyze/sample/${sampleId}`);
    }
    
    async getStudyResults(studyId) {
        return this.request(`/api/results/${studyId}`);
    }
    
    async getLatestResults(studyId) {
        return this.request(`/api/results/${studyId}/latest`);
    }
    
    // ==================== Recommendations ====================
    
    async getRecommendations(studyId) {
        return this.request(`/api/recommendations/${studyId}`);
    }
    
    // ==================== Comparative Analysis ====================
    
    async compareConditions(studyId) {
        return this.request(`/api/compare/${studyId}`);
    }
    
    // ==================== Direct Calculation ====================
    
    async calculate(params) {
        const queryParams = new URLSearchParams({
            initial_api_percent: params.initialApi || 100,
            final_api_percent: params.finalApi,
            total_degradants_percent: params.totalDegradants,
            theoretical_mass: params.theoreticalMass || 100
        });
        
        if (params.recoveredMass) {
            queryParams.append('recovered_mass', params.recoveredMass);
        }
        
        return this.request(`/api/calculate?${queryParams}`, {
            method: 'POST'
        });
    }
    
    // ==================== Utility ====================
    
    async getThresholds() {
        return this.request('/api/thresholds');
    }
    
    async resetDemoData() {
        return this.request('/api/reset-demo', { method: 'POST' });
    }
    
    async healthCheck() {
        return this.request('/api/health');
    }
}

// Global API instance
const api = new TrueMassAPI();

// Export for modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { TrueMassAPI, api };
}
