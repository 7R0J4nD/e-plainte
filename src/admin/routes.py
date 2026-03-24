from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from utilities.dependencies import require_role

from utilities.exceptions import UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException
from src.auth.controllers import AuthController
from src.locations.controllers import GeographyController
from src.users.models import User, Role
from src.users.schemas import UserOut, RoleOut, RoleCreate, RoleUpdate, PromoteToStaff
from src.users.controllers import UserController, RoleController
from src.locations.schemas import LocationCreate




router = APIRouter()

UserCtrl = UserController()
RoleCtrl = RoleController()
AuthCtrl = AuthController()
LocationCtrl = GeographyController()




"""
                ADMIN ROUTES WHO CAN MANAGE USERS
"""
@router.get(
    "/users", response_model=list[UserOut], status_code=status.HTTP_200_OK, tags=["Admin Users"],
    dependencies=[Depends(require_role(["ADMIN"]))]
)
async def read_users(
        db: Session = Depends(get_db),
        is_active: bool = None,
        #current_user: User = Depends(AuthCtrl.get_current_user)
):
    """Retrieve all users."""
    try:
        users = UserCtrl.get_all_users(db, is_active)
        return users

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users !",
        ) from e


@router.get("/users/{user_id}", response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Users"])
async def read_user(
        db: Session = Depends(get_db),
        user_id: str = None,
        current_user: User = Depends(AuthCtrl.get_current_user)
):

    try:
        user = UserCtrl.get_user_by_identifier(db, user_id=user_id)
        if not user:
            raise UserNotFoundException
        return user

    except UserNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user !",
        ) from e


# todo: add dependencies user role can change a simple user's role
@router.patch("/users/{user_id}/role", response_model=UserOut, tags=["Admin Users"])
async def update_user_role(
        user_id: str,
        new_role_code: str,
        db: Session = Depends(get_db)
):
    """
    Permet à un admin de modifier le rôle d’un utilisateur.
    """
    try:
        user = RoleCtrl.update_users_role(db, new_role_code, user_id)
        return user

    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e


@router.post("/users/{user_id}/promote", response_model=UserOut, tags=["Admin Staff"])
def promote_user(user_id: str, data: PromoteToStaff, db: Session = Depends(get_db)):
    """API pour transformer un utilisateur en employé."""
    updated_user = UserController.promote_to_staff(db, user_id, data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user

@router.post("/users/{user_id}/demote", response_model=UserOut, tags=["Admin Staff"])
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

@router.post("/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED, tags=["Admin Roles"])
async def create_role(new_role: RoleCreate, db: Session = Depends(get_db)):
    """Create a new role."""
    try:
        role = RoleCtrl.create_role(db, new_role)
        return role

    except RoleAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.get("/roles", response_model=list[RoleOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"])
async def read_roles(db: Session = Depends(get_db)):
    """Retrieve all roles."""

    try:
        roles = RoleCtrl.get_roles(db)
        return roles

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.patch("/roles/{code}", response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"])
async def update_role(code: str, role_in: RoleUpdate, db: Session = Depends(get_db)):
    """Update role."""
    try:
        updated = RoleCtrl.update_role(db, code, role_in)
        return updated

    except RoleNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.delete("/roles/{code}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Roles"])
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
"""
# --- LOCATIONS ENDPOINTS ---

@router.post("/locations", response_model=RoleOut, status_code=status.HTTP_201_CREATED, tags=["Admin Locations"])
async def create_location(new_location: LocationCreate, db: Session = Depends(get_db)):
    """Create a new location."""
    try:
        role = LocationCtrl.create_location(db, new_location)
        return role

    except RoleAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


