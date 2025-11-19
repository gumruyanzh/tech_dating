from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class SwipeBase(BaseModel):
    swiped_profile_id: int
    direction: str = Field(..., pattern="^(left|right)$", description="Swipe direction: 'left' for pass, 'right' for like")


class SwipeCreate(SwipeBase):
    pass


class SwipeResponse(SwipeBase):
    id: int
    user_id: int
    created_at: datetime
    is_match: bool = False

    class Config:
        from_attributes = True


class SwipeLimitResponse(BaseModel):
    swipes_today: int
    swipes_remaining: Optional[int] = None  # None for premium users (unlimited)
    is_premium: bool
    daily_limit: Optional[int] = None  # None for premium users (unlimited)

    class Config:
        from_attributes = True


class MatchResponse(BaseModel):
    id: int
    user_id: int
    matched_user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SwipeStatsResponse(BaseModel):
    total_swipes: int
    total_likes: int
    total_passes: int
    total_matches: int
    swipes_today: int

    class Config:
        from_attributes = True
