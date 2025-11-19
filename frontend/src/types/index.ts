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
  nature_theme?: string;
  nature_elements?: string;
  skills: TechSkill[];
  work_experiences: WorkExperience[];
  created_at?: string;
  updated_at?: string;
}

// Nature theme types (TDP-36)
export type NatureTheme = 'forest' | 'ocean' | 'mountain' | 'desert' | 'garden';

export interface NatureThemeOption {
  id: NatureTheme;
  name: string;
  description: string;
  icon: string;
  colors: {
    primary: string;
    secondary: string;
    accent: string;
    background: string;
  };
}
