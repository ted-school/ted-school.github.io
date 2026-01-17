/**
 * SchoolFlow API Client v4.0
 * Для подключения к backend и синхронизации данных
 * Готово для масштабирования на миллионы пользователей
 */

class SchoolFlowAPI {
    constructor(baseURL = 'https://api.schoolflow.dev/v4') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('sf_auth_token');
        this.syncInterval = null;
        this.requestTimeout = 5000; // 5 seconds
    }

    // Authentication
    async login(id, name) {
        return this.request('POST', '/auth/login', { id, name });
    }

    async register(userData) {
        return this.request('POST', '/auth/register', userData);
    }

    async logout() {
        localStorage.removeItem('sf_auth_token');
        this.token = null;
        return this.request('POST', '/auth/logout', {});
    }

    // User Operations
    async getUser(id) {
        return this.request('GET', `/users/${id}`);
    }

    async updateUser(id, userData) {
        return this.request('PUT', `/users/${id}`, userData);
    }

    async batchGetUsers(userIds) {
        // For massive scaling - batch requests
        return this.request('POST', '/users/batch', { ids: userIds });
    }

    // Tasks
    async getTasks(classFilter = null) {
        const params = classFilter ? `?class=${classFilter}` : '';
        return this.request('GET', `/tasks${params}`);
    }

    async completeTask(taskId, userId) {
        return this.request('POST', `/tasks/${taskId}/complete`, { userId });
    }

    // Chat
    async getMessages(classId, limit = 50) {
        return this.request('GET', `/chat/${classId}?limit=${limit}`);
    }

    async sendMessage(classId, message) {
        return this.request('POST', `/chat/${classId}`, { message });
    }

    // Sync - Critical for scaling
    async syncData(changes) {
        return this.request('POST', '/sync', {
            timestamp: Date.now(),
            changes: changes
        });
    }

    async getPendingSync() {
        return this.request('GET', '/sync/pending');
    }

    // Rating/Leaderboard
    async getRating(classId, limit = 100) {
        return this.request('GET', `/rating/${classId}?limit=${limit}`);
    }

    // Shop
    async getShopItems(tier = null) {
        const params = tier ? `?tier=${tier}` : '';
        return this.request('GET', `/shop${params}`);
    }

    async buyItem(itemId) {
        return this.request('POST', '/shop/purchase', { itemId });
    }

    // Analytics (for teachers & admins)
    async getClassStats(classId) {
        return this.request('GET', `/analytics/class/${classId}`);
    }

    async getStudentProgress(classId, studentId) {
        return this.request('GET', `/analytics/progress/${classId}/${studentId}`);
    }

    // Internal request handler with retry logic
    async request(method, endpoint, data = null) {
        const url = this.baseURL + endpoint;
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'X-API-Version': '4.0'
            },
            timeout: this.requestTimeout
        };

        if (this.token) {
            options.headers['Authorization'] = `Bearer ${this.token}`;
        }

        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }

        try {
            const response = await Promise.race([
                fetch(url, options),
                new Promise((_, reject) =>
                    setTimeout(() => reject(new Error('Request timeout')), this.requestTimeout)
                )
            ]);

            if (!response.ok) {
                throw new Error(`API Error: ${response.status} ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API Request failed:', error);

            // Return offline fallback
            return {
                success: false,
                error: error.message,
                offline: true,
                cachedData: this.getCachedData(endpoint)
            };
        }
    }

    // Cache layer for offline support
    getCachedData(endpoint) {
        const cache = localStorage.getItem(`api_cache_${endpoint}`);
        return cache ? JSON.parse(cache) : null;
    }

    setCachedData(endpoint, data) {
        localStorage.setItem(`api_cache_${endpoint}`, JSON.stringify({
            timestamp: Date.now(),
            data: data
        }));
    }

    // Start automatic sync
    startAutoSync(interval = 30000) { // 30 seconds
        this.syncInterval = setInterval(() => {
            this.syncData({}).catch(err => {
                console.log('Auto-sync error:', err);
            });
        }, interval);
    }

    stopAutoSync() {
        if (this.syncInterval) {
            clearInterval(this.syncInterval);
            this.syncInterval = null;
        }
    }
}

// Global instance - accessible from anywhere
window.SF_API = new SchoolFlowAPI();

// Auto-start sync when online
window.addEventListener('online', () => {
    console.log('✅ Back online - starting sync');
    window.SF_API.startAutoSync();
});

window.addEventListener('offline', () => {
    console.log('📡 Offline mode');
    window.SF_API.stopAutoSync();
});