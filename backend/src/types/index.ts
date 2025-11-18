export interface CreateUserDto {
  email: string;
  password: string;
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

export interface UserResponse {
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
  createdAt: Date;
}

export interface AuthResponse {
  user: UserResponse;
  token: string;
}
