// Authentication & User types (TDP-1)
export interface RegisterFormData {
  email: string;
  password: string;
  confirmPassword: string;
  firstName: string;
  lastName: string;
  age?: number;
  gender?: string;
  location?: string;
  techStack?: string[];
  bio?: string;
  githubUrl?: string;
  linkedinUrl?: string;
}

export enum SubscriptionTier {
  BASIC = 'basic',
  PREMIUM = 'premium',
  ELITE = 'elite',
}

export interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  age?: number;
  gender?: string;
  location?: string;
  techStack: string[];
  bio?: string;
  githubUrl?: string;
  linkedinUrl?: string;
  subscription_tier: SubscriptionTier;
  subscription_active: boolean;
  subscription_expiry_date?: string;
  createdAt: string;
}

export interface UserSubscriptionUpdate {
  subscription_tier: SubscriptionTier;
  subscription_expiry_date?: string;
}

export interface AuthResponse {
  user: User;
  token: string;
}

export interface ApiResponse<T> {
  status: 'success' | 'error';
  data?: T;
  message?: string;
  errors?: Array<{ field: string; message: string }>;
}

// Tech Profile types (TDP-2)
export interface TechSkill {
  id?: number;
  skill_name: string;
  proficiency_level: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  years_used: number;
  category?: string;
}

export interface WorkExperience {
  id?: number;
  company: string;
  job_title: string;
  description?: string;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  technologies_used?: string;
}

export interface TechProfile {
  id?: number;
  user_id?: string;
  bio?: string;
  profile_photo_url?: string;
  github_url?: string;
  linkedin_url?: string;
  portfolio_url?: string;
  years_of_experience: number;
  job_title?: string;
  company?: string;
  profile_priority_score?: number;
  is_featured?: boolean;
  feature_expiry_date?: string;
  profile_views_count?: number;
  skills: TechSkill[];
  work_experiences: WorkExperience[];
  created_at?: string;
  updated_at?: string;
}
