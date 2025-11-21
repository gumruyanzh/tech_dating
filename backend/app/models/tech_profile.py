from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Table, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class TechProfile(Base):
    __tablename__ = "tech_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    bio = Column(Text)
    profile_photo_url = Column(String, nullable=True)
    github_url = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    portfolio_url = Column(String, nullable=True)
    years_of_experience = Column(Integer, default=0)
    job_title = Column(String, nullable=True)
    company = Column(String, nullable=True)

    # Priority visibility fields for premium users
    profile_priority_score = Column(Float, default=0.0, nullable=False, index=True)
    is_featured = Column(Boolean, default=False, nullable=False)
    feature_expiry_date = Column(DateTime(timezone=True), nullable=True)
    profile_views_count = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="tech_profile")
    skills = relationship("TechSkill", back_populates="tech_profile", cascade="all, delete-orphan")
    work_experiences = relationship("WorkExperience", back_populates="tech_profile", cascade="all, delete-orphan")


class TechSkill(Base):
    __tablename__ = "tech_skills"

    id = Column(Integer, primary_key=True, index=True)
    tech_profile_id = Column(Integer, ForeignKey("tech_profiles.id"), nullable=False)
    skill_name = Column(String, nullable=False)
    proficiency_level = Column(String, nullable=False)  # beginner, intermediate, advanced, expert
    years_used = Column(Integer, default=0)
    category = Column(String, nullable=True)  # programming_language, framework, tool, database, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tech_profile = relationship("TechProfile", back_populates="skills")


class WorkExperience(Base):
    __tablename__ = "work_experiences"

    id = Column(Integer, primary_key=True, index=True)
    tech_profile_id = Column(Integer, ForeignKey("tech_profiles.id"), nullable=False)
    company = Column(String, nullable=False)
    job_title = Column(String, nullable=False)
    description = Column(Text)
    start_date = Column(String, nullable=False)  # YYYY-MM format
    end_date = Column(String, nullable=True)  # YYYY-MM format, null if current
    is_current = Column(Integer, default=0)  # 0 for false, 1 for true
    technologies_used = Column(Text)  # Comma-separated list
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tech_profile = relationship("TechProfile", back_populates="work_experiences")
