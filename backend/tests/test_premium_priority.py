"""
Tests for premium user priority visibility feature (TDP-33)
"""
import pytest
from datetime import datetime, timedelta
from app.models.user import User, SubscriptionTier
from app.models.tech_profile import TechProfile, TechSkill
from app.services.priority_service import (
    calculate_profile_priority_score,
    update_profile_priority_score,
    feature_profile,
    increment_profile_views
)


def test_basic_user_priority_score(db_session):
    """Test that basic users have lower priority score"""
    # Create basic user
    user = User(
        email="basic@test.com",
        hashed_password="hashed",
        full_name="Basic User",
        subscription_tier=SubscriptionTier.BASIC,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create profile with minimal info
    profile = TechProfile(
        user_id=user.id,
        years_of_experience=2
    )
    db_session.add(profile)
    db_session.commit()

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Basic users should have low score (0 + minimal completeness)
    assert score >= 0.0
    assert score < 50.0


def test_premium_user_priority_score(db_session):
    """Test that premium users have higher priority score"""
    # Create premium user
    user = User(
        email="premium@test.com",
        hashed_password="hashed",
        full_name="Premium User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create profile with minimal info
    profile = TechProfile(
        user_id=user.id,
        years_of_experience=5
    )
    db_session.add(profile)
    db_session.commit()

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Premium users should have score of 100 (base) + 50 (active) = 150+
    assert score >= 150.0


def test_elite_user_priority_score(db_session):
    """Test that elite users have highest priority score"""
    # Create elite user
    user = User(
        email="elite@test.com",
        hashed_password="hashed",
        full_name="Elite User",
        subscription_tier=SubscriptionTier.ELITE,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create profile
    profile = TechProfile(
        user_id=user.id,
        years_of_experience=10
    )
    db_session.add(profile)
    db_session.commit()

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Elite users should have score of 200 (base) + 100 (active) = 300+
    assert score >= 300.0


def test_profile_completeness_affects_score(db_session):
    """Test that complete profiles get higher scores"""
    # Create user
    user = User(
        email="complete@test.com",
        hashed_password="hashed",
        full_name="Complete User",
        subscription_tier=SubscriptionTier.BASIC,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create complete profile
    profile = TechProfile(
        user_id=user.id,
        bio="Test bio",
        profile_photo_url="photo.jpg",
        github_url="https://github.com/test",
        linkedin_url="https://linkedin.com/test",
        portfolio_url="https://portfolio.com",
        years_of_experience=5,
        job_title="Software Engineer",
        company="Tech Co"
    )
    db_session.add(profile)
    db_session.flush()

    # Add skills
    skill = TechSkill(
        tech_profile_id=profile.id,
        skill_name="Python",
        proficiency_level="advanced",
        years_used=5
    )
    db_session.add(skill)
    db_session.commit()
    db_session.refresh(profile)

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Complete profile should get all completeness points (50)
    assert score >= 50.0


def test_featured_profile_boost(db_session):
    """Test that featured profiles get significant boost"""
    # Create user
    user = User(
        email="featured@test.com",
        hashed_password="hashed",
        full_name="Featured User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create profile
    profile = TechProfile(
        user_id=user.id,
        years_of_experience=3,
        is_featured=True,
        feature_expiry_date=datetime.now() + timedelta(days=7)
    )
    db_session.add(profile)
    db_session.commit()

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Featured profiles should get 500 point boost
    assert score >= 500.0


def test_expired_featured_status(db_session):
    """Test that expired featured status doesn't give boost"""
    # Create user
    user = User(
        email="expired@test.com",
        hashed_password="hashed",
        full_name="Expired User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    # Create profile with expired featured status
    profile = TechProfile(
        user_id=user.id,
        years_of_experience=3,
        is_featured=True,
        feature_expiry_date=datetime.now() - timedelta(days=1)
    )
    db_session.add(profile)
    db_session.commit()

    # Calculate score
    score = calculate_profile_priority_score(profile, user)

    # Should not get featured boost (500)
    assert score < 500.0


def test_update_profile_priority_score_function(db_session):
    """Test the update_profile_priority_score function"""
    # Create user and profile
    user = User(
        email="update@test.com",
        hashed_password="hashed",
        full_name="Update User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    profile = TechProfile(
        user_id=user.id,
        years_of_experience=5,
        profile_priority_score=0.0  # Start with 0
    )
    db_session.add(profile)
    db_session.commit()

    # Update priority score
    update_profile_priority_score(profile.id, db_session)
    db_session.refresh(profile)

    # Score should be updated
    assert profile.profile_priority_score > 0.0


def test_feature_profile_function(db_session):
    """Test the feature_profile function"""
    # Create user and profile
    user = User(
        email="feature@test.com",
        hashed_password="hashed",
        full_name="Feature User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    profile = TechProfile(
        user_id=user.id,
        years_of_experience=5,
        is_featured=False
    )
    db_session.add(profile)
    db_session.commit()

    # Feature the profile for 7 days
    result = feature_profile(profile.id, 7, db_session)
    db_session.refresh(profile)

    # Check results
    assert result is True
    assert profile.is_featured is True
    assert profile.feature_expiry_date is not None
    assert profile.profile_priority_score > 0.0


def test_increment_profile_views(db_session):
    """Test the increment_profile_views function"""
    # Create user and profile
    user = User(
        email="views@test.com",
        hashed_password="hashed",
        full_name="Views User",
        subscription_tier=SubscriptionTier.BASIC,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    profile = TechProfile(
        user_id=user.id,
        years_of_experience=3,
        profile_views_count=0
    )
    db_session.add(profile)
    db_session.commit()

    # Increment views
    initial_views = profile.profile_views_count
    increment_profile_views(profile.id, db_session)
    db_session.refresh(profile)

    # Check that views increased
    assert profile.profile_views_count == initial_views + 1


def test_list_profiles_prioritizes_premium(client, db_session):
    """Test that the list endpoint prioritizes premium users"""
    # Create basic user
    basic_user = User(
        email="basic@list.com",
        hashed_password="hashed",
        full_name="Basic List User",
        subscription_tier=SubscriptionTier.BASIC,
        subscription_active=True
    )
    db_session.add(basic_user)
    db_session.flush()

    basic_profile = TechProfile(
        user_id=basic_user.id,
        years_of_experience=2,
        profile_priority_score=0.0
    )
    db_session.add(basic_profile)

    # Create premium user
    premium_user = User(
        email="premium@list.com",
        hashed_password="hashed",
        full_name="Premium List User",
        subscription_tier=SubscriptionTier.PREMIUM,
        subscription_active=True
    )
    db_session.add(premium_user)
    db_session.flush()

    premium_profile = TechProfile(
        user_id=premium_user.id,
        years_of_experience=5,
        profile_priority_score=150.0
    )
    db_session.add(premium_profile)
    db_session.commit()

    # List profiles
    response = client.get("/api/v1/tech-profiles/?skip=0&limit=10")
    assert response.status_code == 200

    profiles = response.json()
    assert len(profiles) == 2

    # Premium profile should come first
    assert profiles[0]["user_id"] == premium_user.id
    assert profiles[1]["user_id"] == basic_user.id


def test_subscription_update_updates_priority(client, db_session):
    """Test that updating subscription updates profile priority"""
    # Create user with basic tier
    user = User(
        email="upgrade@test.com",
        hashed_password="hashed",
        full_name="Upgrade User",
        subscription_tier=SubscriptionTier.BASIC,
        subscription_active=True
    )
    db_session.add(user)
    db_session.flush()

    profile = TechProfile(
        user_id=user.id,
        years_of_experience=5,
        profile_priority_score=10.0
    )
    db_session.add(profile)
    db_session.commit()

    initial_score = profile.profile_priority_score

    # Upgrade to premium
    response = client.put(
        f"/api/v1/users/{user.id}/subscription",
        json={
            "subscription_tier": "premium"
        }
    )
    assert response.status_code == 200

    # Refresh profile and check score increased
    db_session.refresh(profile)
    assert profile.profile_priority_score > initial_score
