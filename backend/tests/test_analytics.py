"""
Tests for analytics endpoints (Premium feature)
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta, date
from app.main import app
from app.core.database import Base, engine
from app.models.user import User
from app.models.analytics import MatchAnalytics
from app.services.auth import create_access_token, get_password_hash

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def create_test_user(email: str, full_name: str, is_premium: bool = False):
    """Helper to create a test user."""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        user = User(
            email=email,
            hashed_password=get_password_hash("testpass123"),
            full_name=full_name,
            is_premium=is_premium,
            premium_expires_at=datetime.utcnow() + timedelta(days=365) if is_premium else None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


def create_analytics_data(user_id: int, days_ago: int = 0):
    """Helper to create analytics data for testing."""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        analytics = MatchAnalytics(
            user_id=user_id,
            profile_views=10,
            likes_sent=5,
            likes_received=8,
            passes_sent=2,
            passes_received=3,
            mutual_matches=2,
            date=date.today() - timedelta(days=days_ago),
        )
        db.add(analytics)
        db.commit()
        db.refresh(analytics)
        return analytics
    finally:
        db.close()


def get_auth_header(user_id: int):
    """Generate auth header with JWT token."""
    token = create_access_token(data={"sub": str(user_id)})
    return {"Authorization": f"Bearer {token}"}


class TestAnalyticsEndpoints:
    """Test analytics-related endpoints (Premium features)."""

    def test_get_analytics_summary_premium_user(self):
        """Test that premium users can access analytics summary."""
        user = create_test_user("premium@test.com", "Premium User", is_premium=True)

        # Create some analytics data
        create_analytics_data(user.id, days_ago=0)
        create_analytics_data(user.id, days_ago=1)
        create_analytics_data(user.id, days_ago=2)

        response = client.get(
            "/api/v1/analytics/summary?days=7",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 200
        data = response.json()

        # Verify summary structure
        assert "total_profile_views" in data
        assert "total_likes_sent" in data
        assert "total_likes_received" in data
        assert "total_mutual_matches" in data
        assert "match_rate" in data
        assert "response_rate" in data
        assert "daily_analytics" in data

        # Verify calculated values
        assert data["total_profile_views"] == 30  # 10 views * 3 days
        assert data["total_likes_sent"] == 15
        assert data["total_likes_received"] == 24

    def test_get_analytics_summary_non_premium_user_denied(self):
        """Test that non-premium users cannot access analytics."""
        user = create_test_user("regular@test.com", "Regular User", is_premium=False)

        response = client.get(
            "/api/v1/analytics/summary",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 403
        assert "Premium subscription required" in response.json()["detail"]

    def test_get_analytics_insights_premium_user(self):
        """Test that premium users can access detailed insights."""
        user = create_test_user("premium@test.com", "Premium User", is_premium=True)

        # Create analytics data
        create_analytics_data(user.id, days_ago=0)
        create_analytics_data(user.id, days_ago=1)

        response = client.get(
            "/api/v1/analytics/insights?days=30",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 200
        data = response.json()

        # Verify insights structure
        assert "summary" in data
        assert "average_daily_views" in data
        assert "average_daily_likes_received" in data
        assert "recommendation" in data

        # Verify recommendation exists
        assert len(data["recommendation"]) > 0

    def test_get_analytics_insights_non_premium_denied(self):
        """Test that non-premium users cannot access insights."""
        user = create_test_user("regular@test.com", "Regular User", is_premium=False)

        response = client.get(
            "/api/v1/analytics/insights",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 403

    def test_analytics_with_expired_premium(self):
        """Test that users with expired premium cannot access analytics."""
        from app.core.database import SessionLocal
        db = SessionLocal()
        try:
            user = User(
                email="expired@test.com",
                hashed_password=get_password_hash("testpass123"),
                full_name="Expired Premium User",
                is_premium=True,
                premium_expires_at=datetime.utcnow() - timedelta(days=1),  # Expired
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            response = client.get(
                "/api/v1/analytics/summary",
                headers=get_auth_header(user.id)
            )

            assert response.status_code == 403
            assert "expired" in response.json()["detail"].lower()
        finally:
            db.close()

    def test_analytics_with_custom_date_range(self):
        """Test analytics with different date ranges."""
        user = create_test_user("premium@test.com", "Premium User", is_premium=True)

        # Create data for different days
        for days in range(10):
            create_analytics_data(user.id, days_ago=days)

        # Test 7-day range
        response = client.get(
            "/api/v1/analytics/summary?days=7",
            headers=get_auth_header(user.id)
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["daily_analytics"]) <= 7

        # Test 30-day range
        response = client.get(
            "/api/v1/analytics/summary?days=30",
            headers=get_auth_header(user.id)
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["daily_analytics"]) == 10  # Only 10 days of data created

    def test_analytics_unauthorized_access(self):
        """Test that endpoints require authentication."""
        response = client.get("/api/v1/analytics/summary")
        assert response.status_code == 401

    def test_analytics_empty_data(self):
        """Test analytics with no data returns zeros."""
        user = create_test_user("premium@test.com", "Premium User", is_premium=True)

        response = client.get(
            "/api/v1/analytics/summary?days=30",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_profile_views"] == 0
        assert data["total_likes_sent"] == 0
        assert data["match_rate"] == 0.0
        assert len(data["daily_analytics"]) == 0
