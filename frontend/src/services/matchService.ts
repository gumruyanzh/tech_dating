import axios from 'axios';
import { Match, MutualMatch } from '../types';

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
 * Like a user's profile
 */
export const likeUser = async (targetUserId: number): Promise<Match> => {
  const api = createAuthAxios();
  const response = await api.post(`/matches/like/${targetUserId}`);
  return response.data;
};

/**
 * Pass on a user's profile
 */
export const passUser = async (targetUserId: number): Promise<void> => {
  const api = createAuthAxios();
  await api.post(`/matches/pass/${targetUserId}`);
};

/**
 * Get all mutual matches
 */
export const getMutualMatches = async (): Promise<MutualMatch[]> => {
  const api = createAuthAxios();
  const response = await api.get('/matches/mutual');
  return response.data;
};

/**
 * Get likes sent by current user
 */
export const getSentLikes = async (): Promise<Match[]> => {
  const api = createAuthAxios();
  const response = await api.get('/matches/sent');
  return response.data;
};

/**
 * Get likes received by current user
 */
export const getReceivedLikes = async (): Promise<Match[]> => {
  const api = createAuthAxios();
  const response = await api.get('/matches/received');
  return response.data;
};

/**
 * Record a profile view
 */
export const recordProfileView = async (targetUserId: number): Promise<void> => {
  const api = createAuthAxios();
  await api.post(`/matches/view/${targetUserId}`);
};
