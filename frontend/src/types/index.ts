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
  createdAt: string;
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
  skills: TechSkill[];
  work_experiences: WorkExperience[];
  created_at?: string;
  updated_at?: string;
}

// Match types (TDP-34)
export interface Match {
  id: number;
  user_id: number;
  matched_user_id: number;
  status: 'liked' | 'passed' | 'mutual';
  created_at: string;
  updated_at?: string;
}

export interface MutualMatch {
  match_id: number;
  user_id: number;
  matched_user_id: number;
  matched_at: string;
  matched_user_name?: string;
  matched_user_photo?: string;
}

// Analytics types (TDP-34)
export interface DailyAnalytics {
  date: string;
  profile_views: number;
  likes_sent: number;
  likes_received: number;
  passes_sent: number;
  passes_received: number;
  mutual_matches: number;
}

export interface AnalyticsSummary {
  total_profile_views: number;
  total_likes_sent: number;
  total_likes_received: number;
  total_passes_sent: number;
  total_passes_received: number;
  total_mutual_matches: number;
  match_rate: number;
  response_rate: number;
  daily_analytics: DailyAnalytics[];
}

export interface AnalyticsInsights {
  summary: AnalyticsSummary;
  peak_activity_day?: string;
  best_match_day?: string;
  average_daily_views: number;
  average_daily_likes_received: number;
  recommendation: string;
}
