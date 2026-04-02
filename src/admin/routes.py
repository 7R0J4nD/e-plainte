from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from utilities.dependencies import require_role
from utilities.exceptions import (
    UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException, RessourceAlreadyExistsException,
    RessourceNotFoundException, UnprocessableActionException
)

from src.users.schemas import UserOut, RoleOut, RoleCreate, RoleUpdate, PromoteToStaff, UserRoleUpdate, UserRoleOut
from src.users.controllers import UserController, RoleController

from src.auth.controllers import AuthController

from src.locations.schemas import (
    LocationCreate, LocationOut, LocationUpdate, LocationTreeOut, LocationTypeCreate, LocationTypeOut,
    LocationTypeUpdate
)
from src.locations.controllers import LocationController, LocationTypeController

from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate
from src.organizations.controllers import OrganizationController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintCategoryCreate, ComplaintCategoryOut, ComplaintCategoryUpdate



router = APIRouter()

UserCtrl = UserController()
RoleCtrl = RoleController()
AuthCtrl = AuthController()
LocationCtrl = LocationController()
LocationTCtrl = LocationTypeController()
OrganizationCtrl = OrganizationController()
ComplaintCCtrl = ComplaintCategoryController()




"""
                ADMIN ROUTES WHO CAN MANAGE USERS
                    --- LOCATIONS ENDPOINTS ---
"""
@router.get(
"/users", dependencies=[Depends(require_role(["ADMIN"]))], response_model=list[UserOut],
    status_code=status.HTTP_200_OK, tags=["Admin Users"],
)
async def read_users(db: Session = Depends(get_db), is_active: bool = None):
    """
        Retrieve all users.

        Args:
            db (Session): Session object for the database.
            is_active (bool): User status filter, is active or not.
        Returns:
            List[UserOut]: List of users.
        Raises:
            Exception: All internal error.
    """
    try:
        users = UserCtrl.get_all_users(db, is_active)
        return users

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve users ! {str(e)}",
        ) from e


@router.get(
"/users/{user_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserOut,
    status_code=status.HTTP_200_OK, tags=["Admin Users"]
)
async def read_user(db: Session = Depends(get_db), user_id: str = None):
    """
        Retrieve user by id.

        Args:
            db (Session): Session object for the database.
            user_id (str): User's id.
        Returns:
            user (UserOut): User object.
        Raises:
            RessourceNotFoundException: User not found.
            Exception: All other exception.
    """
    try:
        user = UserCtrl.get_user_by_identifier(db, user_id=user_id)
        if not user:
            raise RessourceNotFoundException
        return user

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve user ! {str(e)}") from e


@router.get(
"/users/{user_id}/role", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserRoleOut,
    status_code=status.HTTP_200_OK, tags=["Admin Users"]
)
async def read_user_role(db: Session = Depends(get_db), user_id: str = None):
    """
        Retrieve user by id and return user's role.

        Args:
            db (Session): Session object for the database.
            user_id (str): User's id.
        Returns:
            Role (UserRoleOut): User role object.
        Raises:
            RessourceNotFoundException: User not found.
            Exception: All other exception.
    """
    try:
        return UserCtrl.retrieve_user_role(db, user_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve user's role ! {str(e)}") from e


@router.patch(
    "/users/{user_id}/role", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserOut,
        status_code=status.HTTP_200_OK, description="Default code ADMIN AGENT USER", tags=["Admin Users"]
)
async def update_user_role(
        user_id: str,
        new_role_code: UserRoleUpdate,
        db: Session = Depends(get_db)
):
    """
    Permet à un admin de modifier le rôle d’un utilisateur.
    """
    try:
        user = RoleCtrl.update_users_role(db, new_role_code.role, user_id)
        return user

    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e


@router.post(
    "/users/{user_id}/promote", dependencies=[Depends(require_role(["ADMIN"]))],
        response_model=UserOut, tags=["Admin Staff"]
)
def promote_user(user_id: str, data: PromoteToStaff, db: Session = Depends(get_db)):
    """API pour transformer un utilisateur en employé."""
    updated_user = UserController.promote_to_staff(db, user_id, data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user

@router.post(
    "/users/{user_id}/demote", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserOut, tags=["Admin Staff"]
)
def demote_user(user_id: str, db: Session = Depends(get_db)):
    """API pour retirer un employé de ses fonctions (devient simple utilisateur)."""
    updated_user = UserController.demote_from_staff(db, user_id)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user



"""
                ADMIN ROUTES WHO CAN MANAGE ROLES
"""
# --- ROLE ENDPOINTS ---

@router.post("/roles", dependencies=[Depends(require_role(["ADMIN"]))], response_model=RoleOut, status_code=status.HTTP_201_CREATED, tags=["Admin Roles"])
async def create_role(new_role: RoleCreate, db: Session = Depends(get_db)):
    """Create a new role."""
    try:
        role = RoleCtrl.create_role(db, new_role)
        return role

    except RoleAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.get("/roles",dependencies=[Depends(require_role(["ADMIN"]))], response_model=list[RoleOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"])
async def read_roles(db: Session = Depends(get_db)):
    """Retrieve all roles."""

    try:
        roles = RoleCtrl.get_roles(db)
        return roles

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.patch("/roles/{code}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"])
async def update_role(code: str, role_in: RoleUpdate, db: Session = Depends(get_db)):
    """Update role."""
    try:
        updated = RoleCtrl.update_role(db, code, role_in)
        return updated

    except RoleNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.delete("/roles/{code}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Roles"])
async def delete_role(code: str, db: Session = Depends(get_db)):
    """Update role."""
    try:
        if not RoleCtrl.delete_role(db, code):
            raise HTTPException(status_code=404, detail="Role not found")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e



"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS
                   --- LOCATION TYPES ENDPOINTS ---
"""

@router.post(
    "/locations-types", dependencies=[Depends(require_role(["ADMIN"]))], response_model=LocationTypeOut,
    status_code=status.HTTP_201_CREATED, tags=["Admin Locations Types"]
)
def create_location_type(data: LocationTypeCreate, db: Session = Depends(get_db)):
    """Crée un nouveau type de localisation (Région, Préfecture, etc.)"""
    try:
        return LocationTypeController.create(db, data)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create location type ! {str(e)}"
        ) from e


@router.get(
    "/locations-types", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[LocationTypeOut],
        status_code=status.HTTP_200_OK, tags=["Admin Locations Types"]
)
def get_location_types(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Récupère tous les types de localisations"""
    try:
        return LocationTCtrl.get_all(db, skip, limit, is_active)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve all location type ! {str(e)}"
        ) from e


@router.get(
    "/locations-types/{type_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=LocationTypeOut,
        status_code=status.HTTP_200_OK, tags=["Admin Locations Types"]
)
def get_location_type(type_id: int, db: Session = Depends(get_db)):
    """Récupère un type de localisation par son ID"""
    try:
        return LocationTypeController.get_by_id(db, type_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve location type ! {str(e)}"
        ) from e


@router.put(
    "/locations-types/types/{type_id}", dependencies=[Depends(require_role(["ADMIN"]))],
        response_model=LocationTypeOut, status_code=status.HTTP_200_OK, tags=["Admin Locations Types"]
)
def update_location_type(type_id: int, data: LocationTypeUpdate, db: Session = Depends(get_db)):
    """Met à jour un type de localisation"""

    try:
        updated = LocationTCtrl.update(db, type_id, data)
        return updated

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update location type ! {str(e)}"
        ) from e


@router.delete(
    "/locations-types/types/{type_id}", dependencies=[Depends(require_role(["ADMIN"]))],
        status_code=status.HTTP_200_OK, tags=["Admin Locations Types"]
)
def delete_location_type(type_id: int, db: Session = Depends(get_db)):
    """Supprime un type de localisation (seulement s'il n'a pas de locations)"""

    try:
        return LocationTCtrl.soft_delete(db, type_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}"
        ) from e



"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS
                     --- LOCATIONS ENDPOINTS ---
"""

@router.post(
    "/locations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=LocationOut,
        status_code=status.HTTP_201_CREATED, tags=["Admin Locations"]
)
async def create_location(new_location: LocationCreate, db: Session = Depends(get_db)):
    """Create a new location."""
    try:

        return LocationCtrl.create(db, new_location)

    except RessourceNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create location ! {str(e)}"
        ) from e


@router.get(
    "/locations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[LocationOut],
        status_code=status.HTTP_201_CREATED, tags=["Admin Locations"]
)
def get_locations(
    type_name: Optional[str] = Query(None, description="Filter by type (eg. region, prefecture, etc.)"),
    type_level: Optional[int] = Query(None, ge=1, le=10, description="Filter by type location level (eg. 1, 2, 3)"),
    parent_id: Optional[int] = Query(None, description="Filter by parent (required parent_id)"),
    db: Session = Depends(get_db)
):
    """Récupère les localisations avec filtres"""
    try:
        if parent_id:
            return LocationController.get_by_parent(db, parent_id)
        elif type_name or type_level:
            return LocationController.get_all_by_type(db, type_name, type_level)
        else:
            # Par défaut, retourner les locations de niveau 1
            return LocationController.get_all_by_type(db, type_level=1)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve all locations ! {str(e)}"
        )from e


@router.get(
"/locations/{location_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=LocationOut,
    status_code=status.HTTP_200_OK, tags=["Admin Locations"]
)
def get_location(location_id: int, db: Session = Depends(get_db)):
    """Récupère une localisation par son ID"""
    try:
        return LocationController.get_by_id(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve locations ! {str(e)}"
        )from e


@router.get(
"/locations/{location_id}/children/", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[LocationOut],
    status_code=status.HTTP_200_OK, tags=["Admin Locations"]
)
def get_location_children(location_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les sous-localisations d'une location"""
    try:
        return LocationController.get_by_parent(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve children locations ! {str(e)}"
        )from e


@router.get(
"/locations/hierarchy/", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[LocationTreeOut],
    status_code=status.HTTP_200_OK, tags=["Admin Locations"]
)
def get_hierarchy(location_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    Récupère la hiérarchie complète des localisations.
    Si location_id est fourni, retourne l'arbre à partir de cette location.
    Sinon, retourne toutes les racines (régions).
    """

    try:
        return LocationCtrl.get_hierarchy(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve locations hierarchy ! {str(e)}"
        )from e


@router.patch(
    "/locations/{location_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=LocationOut,
        status_code=status.HTTP_200_OK, tags=["Admin Locations"]
)
def update_location(location_id: int, update_data: LocationUpdate, db: Session = Depends(get_db)):

    try:
        updated = LocationCtrl.update(db, location_id, update_data)
        return updated

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update location ! {str(e)}"
        ) from e


@router.delete("/locations/{location_id}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=204, tags=["Admin Locations"])
def soft_location_deletion(location_id: int, db: Session = Depends(get_db)):

    try:
        return LocationCtrl.soft_delete(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}") from e


@router.delete("/locations/hard-deletion/{location_id}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=204, tags=["Admin Locations"])
def hard_location_deletion(confirmation: bool, location_id: int, db: Session = Depends(get_db)):

    try:
        return LocationCtrl.hard_delete(db, location_id, confirmation)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}") from e




"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
"""
@router.post("/organizations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, status_code=status.HTTP_201_CREATED, tags=["Admin Organizations"])
def create_organization(org_in: OrganizationCreate, db: Session = Depends(get_db)):
    """Créer un nouvel organe de gestion (Réservé aux admins en théorie)."""

    try:
        return OrganizationCtrl.create(db, org_in)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create organization !") from e


@router.get("/organizations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[OrganizationOut], tags=["Admin Organizations"])
def list_organizations(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    return OrganizationController.get_all(db)


@router.get("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, tags=["Admin Organizations"])
def get_organization(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les détails d'une organisation spécifique."""

    try:
        return OrganizationController.get_organization(db, org_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organization ! {str(e)}") from e


@router.patch("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, tags=["Admin Organizations"])
def update_organization(org_id: int, update_org: OrganizationUpdate, db: Session = Depends(get_db)):

    """Update organization."""
    try:
        updated = OrganizationCtrl.update_organization(db, org_id, update_org)
        return updated

    except RoleNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update organization ! {str(e)}") from e

@router.delete("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Organizations"])
def delete_organization(org_id: int, db: Session = Depends(get_db)):
    """Delete an organization"""
    try:
        if not OrganizationCtrl.delete_organization(db, org_id):
            raise HTTPException(status_code=404, detail="Organization not found !")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete organization !") from e




"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
                  --- COMPLAINT CATEGORY ENDPOINTS ---
"""

@router.post("/complaints/categories", status_code=status.HTTP_201_CREATED, tags=["Admin Complaints"])
def create_complaint_category(c_category: ComplaintCategoryCreate, db: Session = Depends(get_db)):
    """Créer un nouveau type de catégorie de plainte."""

    try:
        return ComplaintCCtrl.create_category(db, c_category)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create complaint category !") from e


@router.get("/complaints/categories", response_model=List[ComplaintCategoryOut], tags=["Admin Complaints"])
def list_complaint_categories(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les categories de plainte."""
    try:
        return ComplaintCCtrl.get_all_complaints_category(db=db)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint categories ! {str(e)}") from e


@router.get("/complaints/categories/{complaint_cat_id}", response_model=ComplaintCategoryOut, tags=["Admin Complaints"])
def get_complaint_category(complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.get_complaints_category(db=db, complaint_cat_id=complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint category ! {str(e)}") from e


@router.patch("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
def update_complaint_category(c_category: ComplaintCategoryUpdate, complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.update_category(db, c_category, complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to update complaint category ! {str(e)}") from e


# todo: verifier si children ne pas autoriser la suppression et renvoyer au hard suppression
@router.delete("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
def soft_delete_complaint_category(cat_complaint_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.delete_category(db, cat_complaint_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to delete complaint category ! {str(e)}") from e

# todo : hard delete
"""
@router.delete("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
def hard_delete_complaint_category(db: Session = Depends(get_db)):
    #Récupérer la liste de tous les organes de gestion.
    return {'success': []}
"""

