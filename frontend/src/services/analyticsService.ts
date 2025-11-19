import axios from 'axios';
import { AnalyticsSummary, AnalyticsInsights } from '../types';

const API_BASE_URL = 'http://localhost:8000/api/v1';

// Get authentication token from localStorage
const getAuthToken = (): string | null => {
  return localStorage.getItem('authToken');
};

// Create axios instance with auth header
const createAuthAxios = () => {
  const token = getAuthToken();
  return axios.create({
    baseURL: API_BASE_URL,
    headers: {
      Authorization: token ? `Bearer ${token}` : '',
    },
  });
};

/**
 * Get analytics summary for premium users
 * @param days Number of days to include in summary (default: 30)
 */
export const getAnalyticsSummary = async (days: number = 30): Promise<AnalyticsSummary> => {
  const api = createAuthAxios();
  const response = await api.get(`/analytics/summary?days=${days}`);
  return response.data;
};

/**
 * Get detailed analytics insights with recommendations for premium users
 * @param days Number of days to include in analysis (default: 30)
 */
export const getAnalyticsInsights = async (days: number = 30): Promise<AnalyticsInsights> => {
  const api = createAuthAxios();
  const response = await api.get(`/analytics/insights?days=${days}`);
  return response.data;
};
