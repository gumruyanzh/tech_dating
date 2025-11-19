from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional, List


class TechSkillCreate(BaseModel):
    skill_name: str
    proficiency_level: str  # beginner, intermediate, advanced, expert
    years_used: int = 0
    category: Optional[str] = None


class TechSkillResponse(BaseModel):
    id: int
    skill_name: str
    proficiency_level: str
    years_used: int
    category: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class WorkExperienceCreate(BaseModel):
    company: str
    job_title: str
    description: Optional[str] = None
    start_date: str  # YYYY-MM format
    end_date: Optional[str] = None  # YYYY-MM format
    is_current: bool = False
    technologies_used: Optional[str] = None


class WorkExperienceResponse(BaseModel):
    id: int
    company: str
    job_title: str
    description: Optional[str] = None
    start_date: str
    end_date: Optional[str] = None
    is_current: int
    technologies_used: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TechProfileCreate(BaseModel):
    bio: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    years_of_experience: int = 0
    job_title: Optional[str] = None
    company: Optional[str] = None
    nature_theme: Optional[str] = None
    nature_elements: Optional[str] = None
    skills: List[TechSkillCreate] = []
    work_experiences: List[WorkExperienceCreate] = []


class TechProfileUpdate(BaseModel):
    bio: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    years_of_experience: Optional[int] = None
    job_title: Optional[str] = None
    company: Optional[str] = None
    nature_theme: Optional[str] = None
    nature_elements: Optional[str] = None


class TechProfileResponse(BaseModel):
    id: int
    user_id: int
    bio: Optional[str] = None
    profile_photo_url: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    years_of_experience: int
    job_title: Optional[str] = None
    company: Optional[str] = None
    nature_theme: Optional[str] = None
    nature_elements: Optional[str] = None
    skills: List[TechSkillResponse] = []
    work_experiences: List[WorkExperienceResponse] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
