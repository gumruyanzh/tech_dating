from sqlalchemy import Column, Integer, Date, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from app.core.database import Base


class MatchAnalytics(Base):
    __tablename__ = "match_analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    profile_views = Column(Integer, default=0)
    likes_sent = Column(Integer, default=0)
    likes_received = Column(Integer, default=0)
    passes_sent = Column(Integer, default=0)
    passes_received = Column(Integer, default=0)
    mutual_matches = Column(Integer, default=0)
    date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Create composite index for efficient queries
    __table_args__ = (
        Index('idx_user_date', 'user_id', 'date', unique=True),
    )
