from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.swipe import (
    SwipeCreate,
    SwipeResponse,
    SwipeLimitResponse,
    MatchResponse,
    SwipeStatsResponse
)
from app.schemas.tech_profile import TechProfileResponse
from app.services.swipe_service import SwipeService
from app.models.user import User

router = APIRouter(prefix="/api/v1/swipes", tags=["swipes"])


@router.get("/limit", response_model=SwipeLimitResponse)
def get_swipe_limit(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current swipe limit status for the user.
    Premium users will see unlimited swipes.
    """
    return SwipeService.check_swipe_limit(db, current_user.id)


@router.post("/", response_model=SwipeResponse, status_code=status.HTTP_201_CREATED)
def create_swipe(
    swipe_data: SwipeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new swipe (left for pass, right for like).
    Premium users bypass daily limits.
    Returns match status if it's a mutual like.
    """
    return SwipeService.create_swipe(db, current_user.id, swipe_data)


@router.get("/stats", response_model=SwipeStatsResponse)
def get_swipe_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get swipe statistics for the current user"""
    return SwipeService.get_swipe_stats(db, current_user.id)


@router.get("/matches", response_model=List[MatchResponse])
def get_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all matches for the current user"""
    matches = SwipeService.get_matches(db, current_user.id)
    return matches


@router.get("/available-profiles", response_model=List[TechProfileResponse])
def get_available_profiles(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get profiles that the user hasn't swiped on yet.
    This endpoint is used for the swipe interface.
    """
    profiles = SwipeService.get_available_profiles(db, current_user.id, skip, limit)
    return profiles
