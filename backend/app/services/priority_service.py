"""
Service for calculating profile priority scores and managing premium visibility features.
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.tech_profile import TechProfile
from app.models.user import User, SubscriptionTier


def calculate_profile_priority_score(profile: TechProfile, user: User) -> float:
    """
    Calculate priority score for a profile based on:
    1. User subscription tier (premium/elite get higher priority)
    2. Profile completeness
    3. Featured status

    Returns:
        float: Priority score (higher = more visible)
    """
    score = 0.0

    # Base score from subscription tier
    tier_scores = {
        SubscriptionTier.BASIC: 0.0,
        SubscriptionTier.PREMIUM: 100.0,
        SubscriptionTier.ELITE: 200.0
    }
    score += tier_scores.get(user.subscription_tier, 0.0)

    # Additional boost for active subscriptions
    if user.subscription_active:
        if user.subscription_tier == SubscriptionTier.PREMIUM:
            score += 50.0
        elif user.subscription_tier == SubscriptionTier.ELITE:
            score += 100.0

    # Profile completeness scoring (up to 50 points)
    completeness_score = 0.0
    if profile.bio:
        completeness_score += 10.0
    if profile.profile_photo_url:
        completeness_score += 10.0
    if profile.github_url:
        completeness_score += 5.0
    if profile.linkedin_url:
        completeness_score += 5.0
    if profile.portfolio_url:
        completeness_score += 5.0
    if profile.job_title:
        completeness_score += 5.0
    if profile.company:
        completeness_score += 5.0
    if len(profile.skills) > 0:
        completeness_score += 5.0

    score += completeness_score

    # Featured profile boost (time-limited boost for premium users)
    if profile.is_featured:
        if profile.feature_expiry_date is None or profile.feature_expiry_date > datetime.now():
            score += 500.0  # Featured profiles appear first
        else:
            # Feature expired, update the status
            profile.is_featured = False

    return score


def update_profile_priority_score(profile_id: int, db: Session) -> None:
    """
    Update the priority score for a specific profile.

    Args:
        profile_id: ID of the profile to update
        db: Database session
    """
    profile = db.query(TechProfile).filter(TechProfile.id == profile_id).first()
    if not profile:
        return

    user = db.query(User).filter(User.id == profile.user_id).first()
    if not user:
        return

    new_score = calculate_profile_priority_score(profile, user)
    profile.profile_priority_score = new_score
    db.commit()


def update_all_priority_scores(db: Session) -> None:
    """
    Recalculate priority scores for all profiles.
    This can be run as a batch job periodically.

    Args:
        db: Database session
    """
    profiles = db.query(TechProfile).all()

    for profile in profiles:
        user = db.query(User).filter(User.id == profile.user_id).first()
        if user:
            new_score = calculate_profile_priority_score(profile, user)
            profile.profile_priority_score = new_score

    db.commit()


def feature_profile(profile_id: int, duration_days: int, db: Session) -> bool:
    """
    Feature a profile (boost visibility) for a specified duration.

    Args:
        profile_id: ID of the profile to feature
        duration_days: Number of days to feature the profile
        db: Database session

    Returns:
        bool: True if successful, False otherwise
    """
    profile = db.query(TechProfile).filter(TechProfile.id == profile_id).first()
    if not profile:
        return False

    profile.is_featured = True
    profile.feature_expiry_date = datetime.now() + timedelta(days=duration_days)

    # Recalculate priority score
    user = db.query(User).filter(User.id == profile.user_id).first()
    if user:
        profile.profile_priority_score = calculate_profile_priority_score(profile, user)

    db.commit()
    return True


def increment_profile_views(profile_id: int, db: Session) -> None:
    """
    Increment the view count for a profile.

    Args:
        profile_id: ID of the profile
        db: Database session
    """
    profile = db.query(TechProfile).filter(TechProfile.id == profile_id).first()
    if profile:
        profile.profile_views_count += 1
        db.commit()
