"""
Database initialization script for creating all tables.
Run this script to initialize the database with all models.
"""

from app.core.database import engine, Base
from app.models import User, TechProfile, TechSkill, WorkExperience, Match, MatchAnalytics


def init_db():
    """Create all tables in the database."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    init_db()
