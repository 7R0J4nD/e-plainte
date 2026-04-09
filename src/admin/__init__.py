from fastapi import APIRouter

from .users_and_roles_route import router as users_router
from .locations_route import router as locations_router
from .routes import router as routes_router



admin_router = APIRouter()


admin_router.include_router(users_router)
admin_router.include_router(locations_router)
admin_router.include_router(routes_router)
