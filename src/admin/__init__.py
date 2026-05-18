from fastapi import APIRouter

from .users_and_roles_route import router as users_router
from .locations_route import router as locations_router
from .complaints_route import router as complaints_router
from .organizations_route import router as organizations_router
from .routes import router as routes_router
from .sts_route import router as sts_router



admin_router = APIRouter()


admin_router.include_router(users_router)
admin_router.include_router(locations_router)
admin_router.include_router(complaints_router)
admin_router.include_router(organizations_router)
admin_router.include_router(routes_router)
admin_router.include_router(sts_router)
