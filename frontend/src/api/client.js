import axios from 'axios';

const BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor — attach JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor — handle 401 redirect
api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login:  (data) => api.post('/auth/login', data),
  me:     ()     => api.get('/auth/me'),
  logout: ()     => api.post('/auth/logout'),
};

export const dashboardAPI = {
  getStats:    ()     => api.get('/dashboard/stats'),
  simulate:    ()     => api.post('/dashboard/simulate'),
};

export const threatsAPI = {
  list:    (params) => api.get('/threats', { params }),
  predict: (data)   => api.post('/threats/predict', data),
  resolve: (id)     => api.patch(`/threats/${id}/resolve`),
};

export const reportsAPI = {
  attackDistribution: ()       => api.get('/reports/attack-distribution'),
  trend:              (days=7) => api.get('/reports/trend', { params: { days } }),
  topIPs:             (limit=10) => api.get('/reports/top-ips', { params: { limit } }),
  topPorts:           (limit=10) => api.get('/reports/top-ports', { params: { limit } }),
};

export const alertsAPI = {
  list:        (params) => api.get('/alerts', { params }),
  markRead:    (id)     => api.patch(`/alerts/${id}/read`),
  markAllRead: ()       => api.patch('/alerts/mark-all-read'),
};

export const WS_URL = BASE_URL.replace('http', 'ws');

export default api;
