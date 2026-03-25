from fastapi import APIRouter

from src.auth.routes import router as auth_router
from src.admin.routes import router as admin_router
from src.users.routes import router as users_router
from src.locations.routes import router as location_router



router = APIRouter(prefix="/api/v1")

# Inclut les sous-routers
router.include_router(auth_router, prefix="/auth", tags=["Auth"])
router.include_router(admin_router, prefix="/admin")
router.include_router(users_router, prefix="/users", tags=["Users"])
router.include_router(location_router, prefix="/locations", tags=["Locations"])

