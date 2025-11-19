from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List


class MatchAnalyticsBase(BaseModel):
    profile_views: int = 0
    likes_sent: int = 0
    likes_received: int = 0
    passes_sent: int = 0
    passes_received: int = 0
    mutual_matches: int = 0
    date: date


class MatchAnalyticsCreate(MatchAnalyticsBase):
    user_id: int


class MatchAnalyticsResponse(MatchAnalyticsBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DailyAnalytics(BaseModel):
    date: date
    profile_views: int
    likes_sent: int
    likes_received: int
    passes_sent: int
    passes_received: int
    mutual_matches: int


class AnalyticsSummary(BaseModel):
    total_profile_views: int
    total_likes_sent: int
    total_likes_received: int
    total_passes_sent: int
    total_passes_received: int
    total_mutual_matches: int
    match_rate: float  # (mutual_matches / likes_sent) * 100
    response_rate: float  # (likes_received / (likes_received + passes_received)) * 100
    daily_analytics: List[DailyAnalytics]


class AnalyticsInsights(BaseModel):
    summary: AnalyticsSummary
    peak_activity_day: Optional[str] = None
    best_match_day: Optional[date] = None
    average_daily_views: float
    average_daily_likes_received: float
    recommendation: str
