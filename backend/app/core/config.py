from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/tech_dating"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_DIR: str = "uploads/profile_photos"
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB

    # Swipe limits
    DAILY_SWIPE_LIMIT_FREE: int = 50
    DAILY_SWIPE_LIMIT_PREMIUM: Optional[int] = None  # None means unlimited

    class Config:
        env_file = ".env"


settings = Settings()
