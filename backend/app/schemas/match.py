from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MatchBase(BaseModel):
    matched_user_id: int
    status: str  # 'liked', 'passed', 'mutual'


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    status: Optional[str] = None


class MatchResponse(MatchBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MutualMatchResponse(BaseModel):
    match_id: int
    user_id: int
    matched_user_id: int
    matched_at: datetime
    matched_user_name: Optional[str] = None
    matched_user_photo: Optional[str] = None

    class Config:
        from_attributes = True
