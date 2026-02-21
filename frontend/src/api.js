import axios from 'axios';
const api = axios.create({ baseURL: 'http://localhost:8000' });
export const mediumApi = {
    getHealth: () => api.get('/health_report'),
    sync: () => api.post('/agents/medium_intel_agent/call', { tool_name: 'sync_medium_claps', arguments: {} })
};
