import axios from 'axios';
import { TechProfile, TechSkill, WorkExperience, User, SwipeCreate, SwipeResponse, SwipeLimitResponse, MatchResponse, SwipeStatsResponse } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// User API
export const registerUser = async (userData: { email: string; password: string; full_name: string }) => {
  const response = await api.post<User>('/users/register', userData);
  return response.data;
};

export const loginUser = async (credentials: { email: string; password: string }) => {
  const response = await api.post('/users/login', credentials);
  return response.data;
};

// Tech Profile API
export const createTechProfile = async (userId: number, profileData: TechProfile) => {
  const response = await api.post<TechProfile>(`/tech-profiles/${userId}`, profileData);
  return response.data;
};

export const getTechProfile = async (userId: number) => {
  const response = await api.get<TechProfile>(`/tech-profiles/${userId}`);
  return response.data;
};

export const updateTechProfile = async (userId: number, profileData: Partial<TechProfile>) => {
  const response = await api.put<TechProfile>(`/tech-profiles/${userId}`, profileData);
  return response.data;
};

export const uploadProfilePhoto = async (userId: number, file: File) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post(`/tech-profiles/${userId}/photo`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Skills API
export const addSkill = async (userId: number, skillData: TechSkill) => {
  const response = await api.post<TechSkill>(`/tech-profiles/${userId}/skills`, skillData);
  return response.data;
};

export const deleteSkill = async (userId: number, skillId: number) => {
  await api.delete(`/tech-profiles/${userId}/skills/${skillId}`);
};

// Work Experience API
export const addWorkExperience = async (userId: number, experienceData: WorkExperience) => {
  const response = await api.post<WorkExperience>(`/tech-profiles/${userId}/experiences`, experienceData);
  return response.data;
};

export const deleteWorkExperience = async (userId: number, experienceId: number) => {
  await api.delete(`/tech-profiles/${userId}/experiences/${experienceId}`);
};

// Browse profiles
export const listTechProfiles = async (skip: number = 0, limit: number = 20) => {
  const response = await api.get<TechProfile[]>(`/tech-profiles/?skip=${skip}&limit=${limit}`);
  return response.data;
};

// Swipe API (TDP-31)
export const getSwipeLimit = async () => {
  const response = await api.get<SwipeLimitResponse>('/swipes/limit');
  return response.data;
};

export const createSwipe = async (swipeData: SwipeCreate) => {
  const response = await api.post<SwipeResponse>('/swipes/', swipeData);
  return response.data;
};

export const getSwipeStats = async () => {
  const response = await api.get<SwipeStatsResponse>('/swipes/stats');
  return response.data;
};

export const getMatches = async () => {
  const response = await api.get<MatchResponse[]>('/swipes/matches');
  return response.data;
};

export const getAvailableProfiles = async (skip: number = 0, limit: number = 20) => {
  const response = await api.get<TechProfile[]>(`/swipes/available-profiles?skip=${skip}&limit=${limit}`);
  return response.data;
};

export default api;
