from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.models.tech_profile import TechProfile, TechSkill, WorkExperience
from app.models.user import User
from app.schemas.tech_profile import (
    TechProfileCreate,
    TechProfileUpdate,
    TechProfileResponse,
    TechSkillCreate,
    TechSkillResponse,
    WorkExperienceCreate,
    WorkExperienceResponse,
)
from app.services.file_upload import save_profile_photo, delete_profile_photo

router = APIRouter()


@router.post("/{user_id}", response_model=TechProfileResponse, status_code=status.HTTP_201_CREATED)
def create_tech_profile(
    user_id: int,
    profile_data: TechProfileCreate,
    db: Session = Depends(get_db)
):
    """Create a tech profile for a user"""
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check if profile already exists
    existing_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if existing_profile:
        raise HTTPException(status_code=400, detail="Tech profile already exists for this user")

    # Create tech profile
    tech_profile = TechProfile(
        user_id=user_id,
        bio=profile_data.bio,
        github_url=profile_data.github_url,
        linkedin_url=profile_data.linkedin_url,
        portfolio_url=profile_data.portfolio_url,
        years_of_experience=profile_data.years_of_experience,
        job_title=profile_data.job_title,
        company=profile_data.company
    )

    db.add(tech_profile)
    db.flush()  # Flush to get the tech_profile.id

    # Add skills
    for skill_data in profile_data.skills:
        skill = TechSkill(
            tech_profile_id=tech_profile.id,
            skill_name=skill_data.skill_name,
            proficiency_level=skill_data.proficiency_level,
            years_used=skill_data.years_used,
            category=skill_data.category
        )
        db.add(skill)

    # Add work experiences
    for exp_data in profile_data.work_experiences:
        experience = WorkExperience(
            tech_profile_id=tech_profile.id,
            company=exp_data.company,
            job_title=exp_data.job_title,
            description=exp_data.description,
            start_date=exp_data.start_date,
            end_date=exp_data.end_date,
            is_current=1 if exp_data.is_current else 0,
            technologies_used=exp_data.technologies_used
        )
        db.add(experience)

    db.commit()
    db.refresh(tech_profile)

    return tech_profile


@router.get("/{user_id}", response_model=TechProfileResponse)
def get_tech_profile(user_id: int, db: Session = Depends(get_db)):
    """Get tech profile for a user"""
    tech_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if not tech_profile:
        raise HTTPException(status_code=404, detail="Tech profile not found")

    return tech_profile


@router.put("/{user_id}", response_model=TechProfileResponse)
def update_tech_profile(
    user_id: int,
    profile_data: TechProfileUpdate,
    db: Session = Depends(get_db)
):
    """Update tech profile for a user"""
    tech_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if not tech_profile:
        raise HTTPException(status_code=404, detail="Tech profile not found")

    # Update fields
    update_data = profile_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(tech_profile, field, value)

    db.commit()
    db.refresh(tech_profile)

    return tech_profile


@router.post("/{user_id}/photo")
async def upload_profile_photo(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload profile photo for a user"""
    tech_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if not tech_profile:
        raise HTTPException(status_code=404, detail="Tech profile not found")

    # Delete old photo if exists
    if tech_profile.profile_photo_url:
        delete_profile_photo(tech_profile.profile_photo_url)

    # Save new photo
    file_path = await save_profile_photo(file, user_id)
    tech_profile.profile_photo_url = file_path

    db.commit()
    db.refresh(tech_profile)

    return {
        "message": "Profile photo uploaded successfully",
        "photo_url": file_path
    }


@router.post("/{user_id}/skills", response_model=TechSkillResponse, status_code=status.HTTP_201_CREATED)
def add_skill(
    user_id: int,
    skill_data: TechSkillCreate,
    db: Session = Depends(get_db)
):
    """Add a skill to user's tech profile"""
    tech_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if not tech_profile:
        raise HTTPException(status_code=404, detail="Tech profile not found")

    skill = TechSkill(
        tech_profile_id=tech_profile.id,
        skill_name=skill_data.skill_name,
        proficiency_level=skill_data.proficiency_level,
        years_used=skill_data.years_used,
        category=skill_data.category
    )

    db.add(skill)
    db.commit()
    db.refresh(skill)

    return skill


@router.delete("/{user_id}/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(user_id: int, skill_id: int, db: Session = Depends(get_db)):
    """Delete a skill from user's tech profile"""
    skill = db.query(TechSkill).join(TechProfile).filter(
        TechProfile.user_id == user_id,
        TechSkill.id == skill_id
    ).first()

    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    db.delete(skill)
    db.commit()

    return None


@router.post("/{user_id}/experiences", response_model=WorkExperienceResponse, status_code=status.HTTP_201_CREATED)
def add_work_experience(
    user_id: int,
    experience_data: WorkExperienceCreate,
    db: Session = Depends(get_db)
):
    """Add work experience to user's tech profile"""
    tech_profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if not tech_profile:
        raise HTTPException(status_code=404, detail="Tech profile not found")

    experience = WorkExperience(
        tech_profile_id=tech_profile.id,
        company=experience_data.company,
        job_title=experience_data.job_title,
        description=experience_data.description,
        start_date=experience_data.start_date,
        end_date=experience_data.end_date,
        is_current=1 if experience_data.is_current else 0,
        technologies_used=experience_data.technologies_used
    )

    db.add(experience)
    db.commit()
    db.refresh(experience)

    return experience


@router.delete("/{user_id}/experiences/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_experience(user_id: int, experience_id: int, db: Session = Depends(get_db)):
    """Delete work experience from user's tech profile"""
    experience = db.query(WorkExperience).join(TechProfile).filter(
        TechProfile.user_id == user_id,
        WorkExperience.id == experience_id
    ).first()

    if not experience:
        raise HTTPException(status_code=404, detail="Work experience not found")

    db.delete(experience)
    db.commit()

    return None


@router.get("/", response_model=List[TechProfileResponse])
def list_tech_profiles(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    List all tech profiles (for browsing/matching).
    Profiles are sorted by priority score, with premium users appearing first.
    """
    from app.services.priority_service import calculate_profile_priority_score

    # Fetch profiles with their associated users, ordered by priority score
    profiles = (
        db.query(TechProfile)
        .join(User, TechProfile.user_id == User.id)
        .order_by(TechProfile.profile_priority_score.desc(), TechProfile.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Update priority scores on-the-fly for accurate ordering
    # (In production, this should be done via a background job)
    for profile in profiles:
        user = db.query(User).filter(User.id == profile.user_id).first()
        if user:
            new_score = calculate_profile_priority_score(profile, user)
            if abs(new_score - profile.profile_priority_score) > 0.01:
                profile.profile_priority_score = new_score

    db.commit()

    return profiles
