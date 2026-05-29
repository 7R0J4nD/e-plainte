from fastapi import APIRouter

from src.auth.routes import router as auth_router
from src.admin import admin_router as admin_router
from src.users.routes import router as users_router
from src.locations.routes import router as location_router
from src.complaints.routes import router as complaint_router
from src.statistics.routes import router as stats_router



router = APIRouter(prefix="/api/v1")

# Inclut les sous-routers
router.include_router(auth_router, prefix="/auth", tags=["Auth"])
router.include_router(admin_router, prefix="/admin")
router.include_router(users_router, prefix="/users", tags=["Users"])
router.include_router(location_router, prefix="/locations", tags=["Locations"])
router.include_router(complaint_router, prefix="/complaints", tags=["Complaints"])
router.include_router(stats_router, prefix="/statistic", tags=["Statistic"])

