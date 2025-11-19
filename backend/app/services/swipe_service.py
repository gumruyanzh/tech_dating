from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from app.models.swipe import Swipe, SwipeLimit, Match, SwipeDirection
from app.models.user import User
from app.schemas.swipe import SwipeCreate, SwipeResponse, SwipeLimitResponse, SwipeStatsResponse
from app.core.config import settings


class SwipeService:
    """Service for handling swipe operations with premium user support"""

    @staticmethod
    def check_swipe_limit(db: Session, user_id: int) -> SwipeLimitResponse:
        """
        Check if user can swipe (considering premium status)
        Premium users have unlimited swipes
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Check if user is premium and if premium subscription is still valid
        is_premium = user.is_premium and (
            user.premium_until is None or
            user.premium_until > datetime.now(timezone.utc)
        )

        # Premium users have unlimited swipes
        if is_premium:
            swipe_limit = db.query(SwipeLimit).filter(SwipeLimit.user_id == user_id).first()
            swipes_today = swipe_limit.swipes_today if swipe_limit else 0

            return SwipeLimitResponse(
                swipes_today=swipes_today,
                swipes_remaining=None,  # Unlimited
                is_premium=True,
                daily_limit=None  # Unlimited
            )

        # For free users, check daily limit
        swipe_limit = db.query(SwipeLimit).filter(SwipeLimit.user_id == user_id).first()

        # Initialize swipe limit if doesn't exist
        if not swipe_limit:
            swipe_limit = SwipeLimit(user_id=user_id, swipes_today=0)
            db.add(swipe_limit)
            db.commit()
            db.refresh(swipe_limit)

        # Reset counter if it's a new day
        now = datetime.now(timezone.utc)
        if swipe_limit.last_reset_date:
            last_reset_naive = swipe_limit.last_reset_date.replace(tzinfo=None) if swipe_limit.last_reset_date.tzinfo is None else swipe_limit.last_reset_date.astimezone(timezone.utc).replace(tzinfo=None)
            now_naive = now.replace(tzinfo=None)

            if last_reset_naive.date() < now_naive.date():
                swipe_limit.swipes_today = 0
                swipe_limit.last_reset_date = now
                db.commit()

        daily_limit = settings.DAILY_SWIPE_LIMIT_FREE
        swipes_remaining = max(0, daily_limit - swipe_limit.swipes_today)

        return SwipeLimitResponse(
            swipes_today=swipe_limit.swipes_today,
            swipes_remaining=swipes_remaining,
            is_premium=False,
            daily_limit=daily_limit
        )

    @staticmethod
    def create_swipe(db: Session, user_id: int, swipe_data: SwipeCreate) -> SwipeResponse:
        """
        Create a swipe and check for matches
        Premium users bypass swipe limits
        """
        # Check if user is trying to swipe themselves
        if user_id == swipe_data.swiped_profile_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot swipe on your own profile"
            )

        # Check if swiped profile exists
        swiped_user = db.query(User).filter(User.id == swipe_data.swiped_profile_id).first()
        if not swiped_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )

        # Check swipe limits
        limit_info = SwipeService.check_swipe_limit(db, user_id)

        # For free users, enforce the limit
        if not limit_info.is_premium and limit_info.swipes_remaining == 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily swipe limit reached. Upgrade to premium for unlimited swipes!"
            )

        # Check if already swiped
        existing_swipe = db.query(Swipe).filter(
            and_(
                Swipe.user_id == user_id,
                Swipe.swiped_profile_id == swipe_data.swiped_profile_id
            )
        ).first()

        if existing_swipe:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Already swiped on this profile"
            )

        # Create the swipe
        direction_enum = SwipeDirection.RIGHT if swipe_data.direction == "right" else SwipeDirection.LEFT
        new_swipe = Swipe(
            user_id=user_id,
            swiped_profile_id=swipe_data.swiped_profile_id,
            direction=direction_enum
        )
        db.add(new_swipe)

        # Update swipe count
        swipe_limit = db.query(SwipeLimit).filter(SwipeLimit.user_id == user_id).first()
        if swipe_limit:
            swipe_limit.swipes_today += 1
        else:
            swipe_limit = SwipeLimit(user_id=user_id, swipes_today=1)
            db.add(swipe_limit)

        # Check for match if it's a right swipe
        is_match = False
        if swipe_data.direction == "right":
            # Check if the other user also swiped right on this user
            mutual_swipe = db.query(Swipe).filter(
                and_(
                    Swipe.user_id == swipe_data.swiped_profile_id,
                    Swipe.swiped_profile_id == user_id,
                    Swipe.direction == SwipeDirection.RIGHT
                )
            ).first()

            if mutual_swipe:
                # Create a match
                match = Match(
                    user_id=user_id,
                    matched_user_id=swipe_data.swiped_profile_id
                )
                db.add(match)
                is_match = True

        db.commit()
        db.refresh(new_swipe)

        return SwipeResponse(
            id=new_swipe.id,
            user_id=new_swipe.user_id,
            swiped_profile_id=new_swipe.swiped_profile_id,
            direction=new_swipe.direction.value,
            created_at=new_swipe.created_at,
            is_match=is_match
        )

    @staticmethod
    def get_swipe_stats(db: Session, user_id: int) -> SwipeStatsResponse:
        """Get swipe statistics for a user"""
        total_swipes = db.query(Swipe).filter(Swipe.user_id == user_id).count()
        total_likes = db.query(Swipe).filter(
            and_(Swipe.user_id == user_id, Swipe.direction == SwipeDirection.RIGHT)
        ).count()
        total_passes = db.query(Swipe).filter(
            and_(Swipe.user_id == user_id, Swipe.direction == SwipeDirection.LEFT)
        ).count()
        total_matches = db.query(Match).filter(
            or_(Match.user_id == user_id, Match.matched_user_id == user_id)
        ).count()

        # Get today's swipes
        swipe_limit = db.query(SwipeLimit).filter(SwipeLimit.user_id == user_id).first()
        swipes_today = swipe_limit.swipes_today if swipe_limit else 0

        return SwipeStatsResponse(
            total_swipes=total_swipes,
            total_likes=total_likes,
            total_passes=total_passes,
            total_matches=total_matches,
            swipes_today=swipes_today
        )

    @staticmethod
    def get_matches(db: Session, user_id: int):
        """Get all matches for a user"""
        matches = db.query(Match).filter(
            or_(Match.user_id == user_id, Match.matched_user_id == user_id)
        ).all()
        return matches

    @staticmethod
    def get_available_profiles(db: Session, user_id: int, skip: int = 0, limit: int = 20):
        """Get profiles that user hasn't swiped on yet"""
        # Get IDs of profiles already swiped
        swiped_ids = db.query(Swipe.swiped_profile_id).filter(Swipe.user_id == user_id).all()
        swiped_ids = [sid[0] for sid in swiped_ids]

        # Get profiles excluding already swiped and self
        from app.models.tech_profile import TechProfile
        available_profiles = db.query(TechProfile).filter(
            and_(
                TechProfile.user_id != user_id,
                ~TechProfile.user_id.in_(swiped_ids) if swiped_ids else True
            )
        ).offset(skip).limit(limit).all()

        return available_profiles
