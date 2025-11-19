"""
API endpoints for match analytics (Premium feature).
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.auth import require_premium
from app.services.analytics import get_analytics_summary, get_analytics_insights
from app.models.user import User
from app.schemas.analytics import AnalyticsSummary, AnalyticsInsights

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def get_my_analytics_summary(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to include in summary"),
    current_user: User = Depends(require_premium),
    db: Session = Depends(get_db),
):
    """
    Get analytics summary for the current premium user.

    Premium users can view their match statistics including:
    - Total profile views
    - Likes sent and received
    - Passes sent and received
    - Mutual matches
    - Match rate and response rate
    - Daily breakdown of analytics

    Args:
        days: Number of days to include (1-365, default: 30)

    Returns:
        Analytics summary with statistics
    """
    return get_analytics_summary(db, current_user.id, days)


@router.get("/insights", response_model=AnalyticsInsights)
def get_my_analytics_insights(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to include in analysis"),
    current_user: User = Depends(require_premium),
    db: Session = Depends(get_db),
):
    """
    Get detailed analytics insights with personalized recommendations.

    Premium users get advanced insights including:
    - All statistics from summary
    - Peak activity day
    - Best match day
    - Average daily metrics
    - Personalized recommendations for improving match success

    Args:
        days: Number of days to include (1-365, default: 30)

    Returns:
        Analytics insights with recommendations
    """
    return get_analytics_insights(db, current_user.id, days)
