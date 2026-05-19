
from fastapi import APIRouter

from .permissions_route import router as permissions_router
from .staff_route import router as staff_router
from .users_route import router as users_router
from .roles_route import router as roles_router
from .locations_route import router as locations_router
from .locations_type_route import router as locations_type_router
from .complaints_route import router as complaints_router
from .organizations_route import router as organizations_router
from .organization_competence_route import router as organization_competence_router
from .complaints_categories_route import router as complaints_categories_router
from .sts_route import router as sts_router

admin_router = APIRouter()

# Chaque route dynamique sera isolée derrière son préfixe
admin_router.include_router(permissions_router, prefix="/permissions", tags=["Admin Permissions"])
admin_router.include_router(roles_router, prefix="/roles", tags=["Admin Roles"])
admin_router.include_router(staff_router, prefix="/staff", tags=["Admin Staff"])
admin_router.include_router(users_router, prefix="/users", tags=["Admin Users"])
admin_router.include_router(locations_router, prefix="/locations", tags=["Admin Locations"])
admin_router.include_router(locations_type_router, prefix="/locations-types", tags=["Admin Locations Type"])
admin_router.include_router(complaints_router, prefix="/complaints", tags=["Admin Complaints"])
admin_router.include_router(complaints_categories_router, prefix="/category-complaints", tags=["Admin Complaints Category"])
admin_router.include_router(organizations_router, prefix="/organizations", tags=["Admin Organizations"])
admin_router.include_router(organization_competence_router, prefix="/org-competences", tags=["Admin Organizations Competences"])
admin_router.include_router(sts_router, prefix="/stats", tags=["Admin Statistics"])
