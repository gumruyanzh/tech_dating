"""
Analytics service for calculating and aggregating match statistics.
"""

from datetime import date, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models.analytics import MatchAnalytics
from app.models.match import Match
from app.schemas.analytics import (
    DailyAnalytics,
    AnalyticsSummary,
    AnalyticsInsights,
)


def get_or_create_daily_analytics(db: Session, user_id: int, target_date: date) -> MatchAnalytics:
    """Get or create analytics record for a specific date."""
    analytics = (
        db.query(MatchAnalytics)
        .filter(
            and_(
                MatchAnalytics.user_id == user_id,
                MatchAnalytics.date == target_date
            )
        )
        .first()
    )

    if not analytics:
        analytics = MatchAnalytics(
            user_id=user_id,
            date=target_date,
            profile_views=0,
            likes_sent=0,
            likes_received=0,
            passes_sent=0,
            passes_received=0,
            mutual_matches=0,
        )
        db.add(analytics)
        db.commit()
        db.refresh(analytics)

    return analytics


def increment_metric(db: Session, user_id: int, metric: str, target_date: date = None):
    """Increment a specific analytics metric for a user."""
    if target_date is None:
        target_date = date.today()

    analytics = get_or_create_daily_analytics(db, user_id, target_date)

    current_value = getattr(analytics, metric, 0)
    setattr(analytics, metric, current_value + 1)

    db.commit()
    db.refresh(analytics)

    return analytics


def record_profile_view(db: Session, user_id: int):
    """Record a profile view for a user."""
    return increment_metric(db, user_id, "profile_views")


def record_like_sent(db: Session, user_id: int):
    """Record a like sent by a user."""
    return increment_metric(db, user_id, "likes_sent")


def record_like_received(db: Session, user_id: int):
    """Record a like received by a user."""
    return increment_metric(db, user_id, "likes_received")


def record_pass_sent(db: Session, user_id: int):
    """Record a pass sent by a user."""
    return increment_metric(db, user_id, "passes_sent")


def record_pass_received(db: Session, user_id: int):
    """Record a pass received by a user."""
    return increment_metric(db, user_id, "passes_received")


def record_mutual_match(db: Session, user1_id: int, user2_id: int):
    """Record a mutual match for both users."""
    today = date.today()
    increment_metric(db, user1_id, "mutual_matches", today)
    increment_metric(db, user2_id, "mutual_matches", today)


def get_analytics_summary(db: Session, user_id: int, days: int = 30) -> AnalyticsSummary:
    """
    Get analytics summary for a user over the specified number of days.

    Args:
        db: Database session
        user_id: User ID
        days: Number of days to include in summary (default: 30)

    Returns:
        AnalyticsSummary with aggregated statistics
    """
    start_date = date.today() - timedelta(days=days)

    # Fetch all analytics records for the period
    analytics_records = (
        db.query(MatchAnalytics)
        .filter(
            and_(
                MatchAnalytics.user_id == user_id,
                MatchAnalytics.date >= start_date
            )
        )
        .order_by(MatchAnalytics.date.desc())
        .all()
    )

    # Calculate totals
    total_profile_views = sum(a.profile_views for a in analytics_records)
    total_likes_sent = sum(a.likes_sent for a in analytics_records)
    total_likes_received = sum(a.likes_received for a in analytics_records)
    total_passes_sent = sum(a.passes_sent for a in analytics_records)
    total_passes_received = sum(a.passes_received for a in analytics_records)
    total_mutual_matches = sum(a.mutual_matches for a in analytics_records)

    # Calculate rates
    match_rate = (total_mutual_matches / total_likes_sent * 100) if total_likes_sent > 0 else 0.0
    total_responses = total_likes_received + total_passes_received
    response_rate = (total_likes_received / total_responses * 100) if total_responses > 0 else 0.0

    # Create daily analytics list
    daily_analytics = [
        DailyAnalytics(
            date=a.date,
            profile_views=a.profile_views,
            likes_sent=a.likes_sent,
            likes_received=a.likes_received,
            passes_sent=a.passes_sent,
            passes_received=a.passes_received,
            mutual_matches=a.mutual_matches,
        )
        for a in analytics_records
    ]

    return AnalyticsSummary(
        total_profile_views=total_profile_views,
        total_likes_sent=total_likes_sent,
        total_likes_received=total_likes_received,
        total_passes_sent=total_passes_sent,
        total_passes_received=total_passes_received,
        total_mutual_matches=total_mutual_matches,
        match_rate=round(match_rate, 2),
        response_rate=round(response_rate, 2),
        daily_analytics=daily_analytics,
    )


def get_analytics_insights(db: Session, user_id: int, days: int = 30) -> AnalyticsInsights:
    """
    Get detailed analytics insights with recommendations for a user.

    Args:
        db: Database session
        user_id: User ID
        days: Number of days to include in analysis (default: 30)

    Returns:
        AnalyticsInsights with summary, trends, and recommendations
    """
    summary = get_analytics_summary(db, user_id, days)

    # Find peak activity day
    if summary.daily_analytics:
        peak_day = max(summary.daily_analytics, key=lambda x: x.profile_views)
        peak_activity_day = peak_day.date.strftime("%A") if peak_day.profile_views > 0 else None

        # Find best match day
        best_match_record = max(summary.daily_analytics, key=lambda x: x.mutual_matches)
        best_match_day = best_match_record.date if best_match_record.mutual_matches > 0 else None

        # Calculate averages
        num_days = len(summary.daily_analytics)
        average_daily_views = summary.total_profile_views / num_days if num_days > 0 else 0.0
        average_daily_likes_received = summary.total_likes_received / num_days if num_days > 0 else 0.0
    else:
        peak_activity_day = None
        best_match_day = None
        average_daily_views = 0.0
        average_daily_likes_received = 0.0

    # Generate recommendation
    recommendation = generate_recommendation(summary, average_daily_views, average_daily_likes_received)

    return AnalyticsInsights(
        summary=summary,
        peak_activity_day=peak_activity_day,
        best_match_day=best_match_day,
        average_daily_views=round(average_daily_views, 2),
        average_daily_likes_received=round(average_daily_likes_received, 2),
        recommendation=recommendation,
    )


def generate_recommendation(
    summary: AnalyticsSummary,
    avg_views: float,
    avg_likes: float
) -> str:
    """Generate personalized recommendation based on analytics."""
    recommendations = []

    # Check profile views
    if avg_views < 5:
        recommendations.append(
            "Your profile is receiving few views. Consider updating your profile photo "
            "and adding more details about your tech skills and projects."
        )

    # Check response rate
    if summary.response_rate < 30 and summary.total_likes_sent > 10:
        recommendations.append(
            f"Your response rate is {summary.response_rate}%. Try being more selective "
            "with your likes to improve match quality."
        )

    # Check match rate
    if summary.match_rate < 10 and summary.total_likes_sent > 20:
        recommendations.append(
            f"Your match rate is {summary.match_rate}%. Consider reviewing profiles more carefully "
            "before liking, and ensure your profile showcases your best technical skills."
        )

    # Check activity level
    if summary.total_likes_sent < 10:
        recommendations.append(
            "You've been relatively inactive. Try browsing more profiles and engaging "
            "with users who share similar tech interests."
        )

    # Positive feedback
    if summary.match_rate > 20:
        recommendations.append(
            f"Great job! Your {summary.match_rate}% match rate is above average. "
            "Keep engaging with profiles that align with your interests."
        )

    if avg_likes > 3:
        recommendations.append(
            f"Your profile is popular with an average of {avg_likes:.1f} likes per day. "
            "Make sure to check your matches regularly!"
        )

    # Default recommendation
    if not recommendations:
        recommendations.append(
            "Keep your profile updated with your latest projects and skills to attract "
            "better matches. Consistency is key!"
        )

    return " ".join(recommendations)
