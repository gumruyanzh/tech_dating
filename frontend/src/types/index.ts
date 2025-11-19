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
  isPremium?: boolean;
  premiumUntil?: string;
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

// Swipe types (TDP-31)
export interface SwipeCreate {
  swiped_profile_id: number;
  direction: 'left' | 'right';
}

export interface SwipeResponse {
  id: number;
  user_id: number;
  swiped_profile_id: number;
  direction: 'left' | 'right';
  created_at: string;
  is_match: boolean;
}

export interface SwipeLimitResponse {
  swipes_today: number;
  swipes_remaining: number | null;  // null means unlimited (premium)
  is_premium: boolean;
  daily_limit: number | null;  // null means unlimited (premium)
}

export interface MatchResponse {
  id: number;
  user_id: number;
  matched_user_id: number;
  created_at: string;
}

export interface SwipeStatsResponse {
  total_swipes: number;
  total_likes: number;
  total_passes: number;
  total_matches: number;
  swipes_today: number;
}
