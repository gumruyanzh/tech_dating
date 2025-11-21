from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin, UserSubscriptionUpdate
from app.services.auth import get_password_hash, verify_password, create_access_token
from datetime import timedelta, datetime
from app.core.config import settings

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login")
def login(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return access token"""
    user = db.query(User).filter(User.email == user_credentials.email).first()

    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Create access token
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.from_orm(user)
    }


@router.get("/me", response_model=UserResponse)
def get_current_user(db: Session = Depends(get_db)):
    """Get current user profile (requires authentication in production)"""
    # In production, this would use JWT token authentication
    # For now, returning a placeholder
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}/subscription", response_model=UserResponse)
def update_user_subscription(
    user_id: int,
    subscription_data: UserSubscriptionUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a user's subscription tier.
    This endpoint upgrades or downgrades a user's subscription.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update subscription tier
    user.subscription_tier = subscription_data.subscription_tier
    user.subscription_active = True

    # Set expiry date if provided, otherwise set default based on tier
    if subscription_data.subscription_expiry_date:
        user.subscription_expiry_date = subscription_data.subscription_expiry_date
    elif subscription_data.subscription_tier.value != "basic":
        # Set default 30-day expiry for premium/elite
        user.subscription_expiry_date = datetime.now() + timedelta(days=30)
    else:
        # Basic tier has no expiry
        user.subscription_expiry_date = None

    db.commit()
    db.refresh(user)

    # Update priority score for user's profile
    from app.models.tech_profile import TechProfile
    from app.services.priority_service import update_profile_priority_score

    profile = db.query(TechProfile).filter(TechProfile.user_id == user_id).first()
    if profile:
        update_profile_priority_score(profile.id, db)

    return user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
