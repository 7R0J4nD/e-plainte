from fastapi import APIRouter

from src.users.routes import router as users_router
from src.admin.routes import router as admin_router


router = APIRouter()

# Inclut les sous-routers
router.include_router(users_router, prefix="/users", tags=["Users"])
router.include_router(admin_router, prefix="/admin", tags=["Admin"])