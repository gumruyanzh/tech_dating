"""
Database initialization script
Creates all tables in the database
"""
import sys
import os

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine, Base
from app.models import User, TechProfile, TechSkill, WorkExperience, Swipe, SwipeLimit, Match


def init_db():
    """Initialize database by creating all tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    print("\nCreated tables:")
    print("- users (with premium fields: is_premium, premium_until)")
    print("- tech_profiles")
    print("- tech_skills")
    print("- work_experiences")
    print("- swipes")
    print("- swipe_limits")
    print("- matches")


if __name__ == "__main__":
    init_db()
