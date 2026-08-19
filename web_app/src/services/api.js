import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Equipment API
export const getEquipment = () => api.get('/equipment/');
export const createEquipment = (data) => api.post('/equipment/', data);
export const updateEquipment = (id, data) => api.put(`/equipment/${id}`, data);
export const deleteEquipment = (id) => api.delete(`/equipment/${id}`);

// Sensor Data API
export const getSensorData = (equipmentId, limit = 100) =>
  api.get(`/equipment/${equipmentId}/sensor-data`, { params: { limit } });

// Predictions API
export const getPredictions = (equipmentId, limit = 50) =>
  api.get(`/predictions/equipment/${equipmentId}`, { params: { limit } });
export const createPrediction = (data) => api.post('/predictions/predict', data);
export const getPredictionExplanation = (equipmentId) =>
  api.get(`/explainability/explain/${equipmentId}`);

// Alerts API
export const getAlerts = (equipmentId, limit = 50) =>
  api.get(`/alerts/equipment/${equipmentId}`, { params: { limit } });

// Health check
export const healthCheck = () => axios.get(`${API_BASE_URL.replace('/api/v1', '')}/health`);

export default api;