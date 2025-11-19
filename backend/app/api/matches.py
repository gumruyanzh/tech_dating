"""
API endpoints for match management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List

from app.core.database import get_db
from app.services.auth import get_current_user
from app.services.analytics import (
    record_like_sent,
    record_like_received,
    record_pass_sent,
    record_pass_received,
    record_mutual_match,
    record_profile_view,
)
from app.models.user import User
from app.models.match import Match
from app.models.tech_profile import TechProfile
from app.schemas.match import MatchResponse, MutualMatchResponse

router = APIRouter(prefix="/matches", tags=["matches"])


@router.post("/like/{target_user_id}", response_model=MatchResponse, status_code=status.HTTP_201_CREATED)
def like_user(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Like a user's profile.
    If the target user has already liked you, creates a mutual match.
    """
    # Prevent liking yourself
    if target_user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot like your own profile"
        )

    # Check if target user exists
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check if already liked or passed
    existing_match = db.query(Match).filter(
        and_(
            Match.user_id == current_user.id,
            Match.matched_user_id == target_user_id
        )
    ).first()

    if existing_match:
        if existing_match.status == "liked":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Already liked this user"
            )
        elif existing_match.status == "mutual":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Already matched with this user"
            )
        else:
            # Update from 'passed' to 'liked'
            existing_match.status = "liked"
            db.commit()
            db.refresh(existing_match)

            # Check for mutual match
            reverse_match = db.query(Match).filter(
                and_(
                    Match.user_id == target_user_id,
                    Match.matched_user_id == current_user.id,
                    Match.status == "liked"
                )
            ).first()

            if reverse_match:
                existing_match.status = "mutual"
                reverse_match.status = "mutual"
                db.commit()
                record_mutual_match(db, current_user.id, target_user_id)

            # Record analytics
            record_like_sent(db, current_user.id)
            record_like_received(db, target_user_id)

            return existing_match

    # Create new like
    new_match = Match(
        user_id=current_user.id,
        matched_user_id=target_user_id,
        status="liked"
    )
    db.add(new_match)
    db.commit()
    db.refresh(new_match)

    # Check if target user has already liked current user
    reverse_match = db.query(Match).filter(
        and_(
            Match.user_id == target_user_id,
            Match.matched_user_id == current_user.id,
            Match.status == "liked"
        )
    ).first()

    if reverse_match:
        # Create mutual match
        new_match.status = "mutual"
        reverse_match.status = "mutual"
        db.commit()
        db.refresh(new_match)
        record_mutual_match(db, current_user.id, target_user_id)

    # Record analytics
    record_like_sent(db, current_user.id)
    record_like_received(db, target_user_id)

    return new_match


@router.post("/pass/{target_user_id}", status_code=status.HTTP_204_NO_CONTENT)
def pass_user(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Pass on a user's profile."""
    # Prevent passing yourself
    if target_user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot pass on your own profile"
        )

    # Check if target user exists
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check if already acted on
    existing_match = db.query(Match).filter(
        and_(
            Match.user_id == current_user.id,
            Match.matched_user_id == target_user_id
        )
    ).first()

    if existing_match:
        if existing_match.status == "passed":
            return  # Already passed, no action needed
        elif existing_match.status == "mutual":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot pass on a mutual match"
            )
        else:
            # Update from 'liked' to 'passed'
            existing_match.status = "passed"
    else:
        # Create new pass
        new_pass = Match(
            user_id=current_user.id,
            matched_user_id=target_user_id,
            status="passed"
        )
        db.add(new_pass)

    db.commit()

    # Record analytics
    record_pass_sent(db, current_user.id)
    record_pass_received(db, target_user_id)


@router.get("/mutual", response_model=List[MutualMatchResponse])
def get_mutual_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all mutual matches for the current user."""
    mutual_matches = db.query(Match).filter(
        and_(
            Match.user_id == current_user.id,
            Match.status == "mutual"
        )
    ).all()

    # Enrich with user information
    result = []
    for match in mutual_matches:
        matched_user = db.query(User).filter(User.id == match.matched_user_id).first()
        tech_profile = db.query(TechProfile).filter(TechProfile.user_id == match.matched_user_id).first()

        result.append(
            MutualMatchResponse(
                match_id=match.id,
                user_id=current_user.id,
                matched_user_id=match.matched_user_id,
                matched_at=match.created_at,
                matched_user_name=matched_user.full_name if matched_user else None,
                matched_user_photo=tech_profile.profile_photo_url if tech_profile else None,
            )
        )

    return result


@router.get("/sent", response_model=List[MatchResponse])
def get_sent_likes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all likes sent by the current user."""
    sent_likes = db.query(Match).filter(
        and_(
            Match.user_id == current_user.id,
            Match.status.in_(["liked", "mutual"])
        )
    ).all()

    return sent_likes


@router.get("/received", response_model=List[MatchResponse])
def get_received_likes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all likes received by the current user."""
    received_likes = db.query(Match).filter(
        and_(
            Match.matched_user_id == current_user.id,
            Match.status.in_(["liked", "mutual"])
        )
    ).all()

    # Transform to show from recipient's perspective
    result = []
    for match in received_likes:
        result.append(
            MatchResponse(
                id=match.id,
                user_id=match.user_id,
                matched_user_id=current_user.id,
                status=match.status,
                created_at=match.created_at,
                updated_at=match.updated_at,
            )
        )

    return result


@router.post("/view/{target_user_id}", status_code=status.HTTP_204_NO_CONTENT)
def record_view(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a profile view."""
    # Check if target user exists
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Don't record viewing your own profile
    if target_user_id != current_user.id:
        record_profile_view(db, target_user_id)
