from fastapi import APIRouter
from .users import router as users_router
from .tech_profiles import router as tech_profiles_router
from .matches import router as matches_router
from .analytics import router as analytics_router

api_router = APIRouter()

api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(tech_profiles_router, prefix="/tech-profiles", tags=["tech-profiles"])
api_router.include_router(matches_router)
api_router.include_router(analytics_router)
