from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index, UniqueConstraint, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class SwipeDirection(enum.Enum):
    LEFT = "left"  # Pass
    RIGHT = "right"  # Like


class Swipe(Base):
    __tablename__ = "swipes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    swiped_profile_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    direction = Column(SQLEnum(SwipeDirection), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Ensure a user can only swipe on a profile once
    __table_args__ = (
        UniqueConstraint('user_id', 'swiped_profile_id', name='unique_swipe'),
        Index('idx_swipes_user_id', 'user_id'),
        Index('idx_swipes_swiped_profile_id', 'swiped_profile_id'),
    )


class SwipeLimit(Base):
    __tablename__ = "swipe_limits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    swipes_today = Column(Integer, default=0, nullable=False)
    last_reset_date = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('idx_swipe_limits_user_id', 'user_id'),
    )


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    matched_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('idx_matches_user_id', 'user_id'),
        Index('idx_matches_matched_user_id', 'matched_user_id'),
    )
