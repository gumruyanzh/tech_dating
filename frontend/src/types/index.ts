export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
}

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
  user_id?: number;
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
