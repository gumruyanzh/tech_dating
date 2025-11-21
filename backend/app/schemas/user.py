from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum


class SubscriptionTier(str, Enum):
    BASIC = "basic"
    PREMIUM = "premium"
    ELITE = "elite"


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    subscription_tier: SubscriptionTier
    subscription_active: bool
    subscription_expiry_date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserSubscriptionUpdate(BaseModel):
    subscription_tier: SubscriptionTier
    subscription_expiry_date: Optional[datetime] = None
