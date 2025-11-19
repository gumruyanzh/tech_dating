import pytest
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.models.user import User
from app.models.swipe import Swipe, SwipeLimit, Match, SwipeDirection
from app.schemas.swipe import SwipeCreate
from app.services.swipe_service import SwipeService
from fastapi import HTTPException


# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def free_user(db):
    """Create a free user for testing"""
    user = User(
        email="free@test.com",
        hashed_password="hashed",
        full_name="Free User",
        is_premium=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def premium_user(db):
    """Create a premium user for testing"""
    user = User(
        email="premium@test.com",
        hashed_password="hashed",
        full_name="Premium User",
        is_premium=True,
        premium_until=datetime.now(timezone.utc) + timedelta(days=30)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def target_user(db):
    """Create a target user to be swiped on"""
    user = User(
        email="target@test.com",
        hashed_password="hashed",
        full_name="Target User"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


class TestSwipeLimits:
    """Test swipe limit checking functionality"""

    def test_free_user_has_daily_limit(self, db, free_user):
        """Free users should have a daily swipe limit"""
        limit_info = SwipeService.check_swipe_limit(db, free_user.id)

        assert limit_info.is_premium is False
        assert limit_info.daily_limit == 50
        assert limit_info.swipes_today == 0
        assert limit_info.swipes_remaining == 50

    def test_premium_user_has_unlimited_swipes(self, db, premium_user):
        """Premium users should have unlimited swipes"""
        limit_info = SwipeService.check_swipe_limit(db, premium_user.id)

        assert limit_info.is_premium is True
        assert limit_info.daily_limit is None
        assert limit_info.swipes_remaining is None

    def test_expired_premium_treated_as_free(self, db):
        """Expired premium users should be treated as free users"""
        expired_user = User(
            email="expired@test.com",
            hashed_password="hashed",
            full_name="Expired Premium",
            is_premium=True,
            premium_until=datetime.now(timezone.utc) - timedelta(days=1)
        )
        db.add(expired_user)
        db.commit()
        db.refresh(expired_user)

        limit_info = SwipeService.check_swipe_limit(db, expired_user.id)

        assert limit_info.is_premium is False
        assert limit_info.daily_limit == 50

    def test_swipe_counter_increments(self, db, free_user, target_user):
        """Swipe counter should increment after each swipe"""
        # Initial state
        limit_before = SwipeService.check_swipe_limit(db, free_user.id)
        assert limit_before.swipes_today == 0

        # Create a swipe
        swipe_data = SwipeCreate(swiped_profile_id=target_user.id, direction="right")
        SwipeService.create_swipe(db, free_user.id, swipe_data)

        # Check updated limit
        limit_after = SwipeService.check_swipe_limit(db, free_user.id)
        assert limit_after.swipes_today == 1
        assert limit_after.swipes_remaining == 49


class TestSwipeCreation:
    """Test swipe creation functionality"""

    def test_create_right_swipe(self, db, free_user, target_user):
        """Should successfully create a right swipe (like)"""
        swipe_data = SwipeCreate(swiped_profile_id=target_user.id, direction="right")
        result = SwipeService.create_swipe(db, free_user.id, swipe_data)

        assert result.user_id == free_user.id
        assert result.swiped_profile_id == target_user.id
        assert result.direction == "right"
        assert result.is_match is False

    def test_create_left_swipe(self, db, free_user, target_user):
        """Should successfully create a left swipe (pass)"""
        swipe_data = SwipeCreate(swiped_profile_id=target_user.id, direction="left")
        result = SwipeService.create_swipe(db, free_user.id, swipe_data)

        assert result.user_id == free_user.id
        assert result.direction == "left"
        assert result.is_match is False

    def test_cannot_swipe_on_self(self, db, free_user):
        """Should not allow swiping on own profile"""
        swipe_data = SwipeCreate(swiped_profile_id=free_user.id, direction="right")

        with pytest.raises(HTTPException) as exc:
            SwipeService.create_swipe(db, free_user.id, swipe_data)

        assert exc.value.status_code == 400
        assert "Cannot swipe on your own profile" in str(exc.value.detail)

    def test_cannot_swipe_same_profile_twice(self, db, free_user, target_user):
        """Should not allow swiping on the same profile twice"""
        swipe_data = SwipeCreate(swiped_profile_id=target_user.id, direction="right")

        # First swipe should succeed
        SwipeService.create_swipe(db, free_user.id, swipe_data)

        # Second swipe should fail
        with pytest.raises(HTTPException) as exc:
            SwipeService.create_swipe(db, free_user.id, swipe_data)

        assert exc.value.status_code == 409
        assert "Already swiped on this profile" in str(exc.value.detail)

    def test_free_user_limit_enforcement(self, db, free_user):
        """Free users should be blocked after reaching daily limit"""
        # Create 50 target users and swipe on them
        for i in range(50):
            target = User(
                email=f"target{i}@test.com",
                hashed_password="hashed",
                full_name=f"Target {i}"
            )
            db.add(target)
            db.commit()
            db.refresh(target)

            swipe_data = SwipeCreate(swiped_profile_id=target.id, direction="right")
            SwipeService.create_swipe(db, free_user.id, swipe_data)

        # 51st swipe should fail
        final_target = User(
            email="final@test.com",
            hashed_password="hashed",
            full_name="Final Target"
        )
        db.add(final_target)
        db.commit()
        db.refresh(final_target)

        swipe_data = SwipeCreate(swiped_profile_id=final_target.id, direction="right")

        with pytest.raises(HTTPException) as exc:
            SwipeService.create_swipe(db, free_user.id, swipe_data)

        assert exc.value.status_code == 429
        assert "Daily swipe limit reached" in str(exc.value.detail)
        assert "premium" in str(exc.value.detail).lower()

    def test_premium_user_no_limit_enforcement(self, db, premium_user):
        """Premium users should bypass daily limits"""
        # Create and swipe on 100 profiles (more than free limit)
        for i in range(100):
            target = User(
                email=f"target{i}@test.com",
                hashed_password="hashed",
                full_name=f"Target {i}"
            )
            db.add(target)
            db.commit()
            db.refresh(target)

            swipe_data = SwipeCreate(swiped_profile_id=target.id, direction="right")
            result = SwipeService.create_swipe(db, premium_user.id, swipe_data)

            assert result.user_id == premium_user.id

        # Verify we can still swipe
        limit_info = SwipeService.check_swipe_limit(db, premium_user.id)
        assert limit_info.swipes_remaining is None  # Unlimited


class TestMatching:
    """Test match detection functionality"""

    def test_mutual_right_swipe_creates_match(self, db, free_user, target_user):
        """Mutual right swipes should create a match"""
        # Target user swipes right on free user first
        swipe1_data = SwipeCreate(swiped_profile_id=free_user.id, direction="right")
        SwipeService.create_swipe(db, target_user.id, swipe1_data)

        # Free user swipes right on target user
        swipe2_data = SwipeCreate(swiped_profile_id=target_user.id, direction="right")
        result = SwipeService.create_swipe(db, free_user.id, swipe2_data)

        assert result.is_match is True

        # Verify match was created in database
        matches = SwipeService.get_matches(db, free_user.id)
        assert len(matches) == 1
        assert matches[0].matched_user_id == target_user.id

    def test_left_swipe_does_not_create_match(self, db, free_user, target_user):
        """Left swipe should not create a match even if other user swiped right"""
        # Target user swipes right on free user
        swipe1_data = SwipeCreate(swiped_profile_id=free_user.id, direction="right")
        SwipeService.create_swipe(db, target_user.id, swipe1_data)

        # Free user swipes left on target user
        swipe2_data = SwipeCreate(swiped_profile_id=target_user.id, direction="left")
        result = SwipeService.create_swipe(db, free_user.id, swipe2_data)

        assert result.is_match is False

        # Verify no match was created
        matches = SwipeService.get_matches(db, free_user.id)
        assert len(matches) == 0


class TestSwipeStats:
    """Test swipe statistics functionality"""

    def test_get_stats_for_new_user(self, db, free_user):
        """New user should have zero stats"""
        stats = SwipeService.get_swipe_stats(db, free_user.id)

        assert stats.total_swipes == 0
        assert stats.total_likes == 0
        assert stats.total_passes == 0
        assert stats.total_matches == 0
        assert stats.swipes_today == 0

    def test_stats_track_likes_and_passes(self, db, free_user):
        """Stats should correctly count likes and passes"""
        # Create 3 target users
        targets = []
        for i in range(3):
            target = User(
                email=f"target{i}@test.com",
                hashed_password="hashed",
                full_name=f"Target {i}"
            )
            db.add(target)
            db.commit()
            db.refresh(target)
            targets.append(target)

        # Swipe right on 2, left on 1
        SwipeService.create_swipe(db, free_user.id, SwipeCreate(swiped_profile_id=targets[0].id, direction="right"))
        SwipeService.create_swipe(db, free_user.id, SwipeCreate(swiped_profile_id=targets[1].id, direction="right"))
        SwipeService.create_swipe(db, free_user.id, SwipeCreate(swiped_profile_id=targets[2].id, direction="left"))

        stats = SwipeService.get_swipe_stats(db, free_user.id)

        assert stats.total_swipes == 3
        assert stats.total_likes == 2
        assert stats.total_passes == 1
        assert stats.swipes_today == 3
