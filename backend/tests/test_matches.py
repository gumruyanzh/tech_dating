"""
Tests for match endpoints
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app
from app.core.database import Base, engine
from app.models.user import User
from app.models.match import Match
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


def get_auth_header(user_id: int):
    """Generate auth header with JWT token."""
    token = create_access_token(data={"sub": str(user_id)})
    return {"Authorization": f"Bearer {token}"}


class TestMatchEndpoints:
    """Test match-related endpoints."""

    def test_like_user_success(self):
        """Test successfully liking a user."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")

        response = client.post(
            f"/api/v1/matches/like/{user2.id}",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 201
        data = response.json()
        assert data["user_id"] == user1.id
        assert data["matched_user_id"] == user2.id
        assert data["status"] == "liked"

    def test_like_user_creates_mutual_match(self):
        """Test that mutual like creates a mutual match."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")

        # User 1 likes User 2
        client.post(
            f"/api/v1/matches/like/{user2.id}",
            headers=get_auth_header(user1.id)
        )

        # User 2 likes User 1 (should create mutual match)
        response = client.post(
            f"/api/v1/matches/like/{user1.id}",
            headers=get_auth_header(user2.id)
        )

        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "mutual"

    def test_like_self_fails(self):
        """Test that users cannot like themselves."""
        user = create_test_user("user@test.com", "Test User")

        response = client.post(
            f"/api/v1/matches/like/{user.id}",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 400
        assert "Cannot like your own profile" in response.json()["detail"]

    def test_like_nonexistent_user_fails(self):
        """Test liking a non-existent user fails."""
        user = create_test_user("user@test.com", "Test User")

        response = client.post(
            "/api/v1/matches/like/99999",
            headers=get_auth_header(user.id)
        )

        assert response.status_code == 404

    def test_pass_user_success(self):
        """Test successfully passing on a user."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")

        response = client.post(
            f"/api/v1/matches/pass/{user2.id}",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 204

    def test_get_mutual_matches(self):
        """Test retrieving mutual matches."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")

        # Create mutual match
        client.post(
            f"/api/v1/matches/like/{user2.id}",
            headers=get_auth_header(user1.id)
        )
        client.post(
            f"/api/v1/matches/like/{user1.id}",
            headers=get_auth_header(user2.id)
        )

        # Get mutual matches
        response = client.get(
            "/api/v1/matches/mutual",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["matched_user_id"] == user2.id
        assert data[0]["matched_user_name"] == "User Two"

    def test_get_sent_likes(self):
        """Test retrieving likes sent by user."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")
        user3 = create_test_user("user3@test.com", "User Three")

        # Like two users
        client.post(
            f"/api/v1/matches/like/{user2.id}",
            headers=get_auth_header(user1.id)
        )
        client.post(
            f"/api/v1/matches/like/{user3.id}",
            headers=get_auth_header(user1.id)
        )

        # Get sent likes
        response = client.get(
            "/api/v1/matches/sent",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_received_likes(self):
        """Test retrieving likes received by user."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")
        user3 = create_test_user("user3@test.com", "User Three")

        # Two users like user1
        client.post(
            f"/api/v1/matches/like/{user1.id}",
            headers=get_auth_header(user2.id)
        )
        client.post(
            f"/api/v1/matches/like/{user1.id}",
            headers=get_auth_header(user3.id)
        )

        # Get received likes
        response = client.get(
            "/api/v1/matches/received",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_record_profile_view(self):
        """Test recording a profile view."""
        user1 = create_test_user("user1@test.com", "User One")
        user2 = create_test_user("user2@test.com", "User Two")

        response = client.post(
            f"/api/v1/matches/view/{user2.id}",
            headers=get_auth_header(user1.id)
        )

        assert response.status_code == 204

    def test_unauthorized_access_fails(self):
        """Test that endpoints require authentication."""
        response = client.get("/api/v1/matches/mutual")
        assert response.status_code == 401
