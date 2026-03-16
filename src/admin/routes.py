from typing import Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from src.users.exceptions import UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException
from core.database import get_db
from src.users.schemas import UserOut, RoleOut, RoleCreate, RoleUpdate
from src.users.controllers import UserController, RoleController



router = APIRouter()

try:
    user_ctrl = UserController()
    role_ctrl = RoleController()
except Exception as ie:
    pass



"""
                ADMIN ROUTES WHO CAN MANAGE USERS
"""
@router.get("/users", response_model=list[UserOut], status_code=status.HTTP_200_OK)
def read_users(
        db: Session = Depends(get_db),
        is_active: bool = None,
        user_id: Optional[str] = Query(None, description="Retrieve user by user_id ")
):
    """Retrieve all users."""
    try:
        if user_id:
            user = user_ctrl.get_user_by_identifier(db, user_id=user_id)
            return [user]
        else:
            users = user_ctrl.get_all_users(db, is_active)
            return users

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users !",
        ) from e


@router.get("/users/{user_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
def read_user(db: Session = Depends(get_db), user_id: str = None):

    try:
        user = user_ctrl.get_user_by_identifier(db, user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user !",
        ) from e


# todo: add dependencies user role can change a simple user's role
@router.patch("/users/{user_id}/role", response_model=UserOut)
def update_user_role(
        user_id: str,
        new_role_code: str,
        db: Session = Depends(get_db)
):
    """
    Permet à un admin de modifier le rôle d’un utilisateur.
    """
    try:
        user = role_ctrl.update_users_role(db, new_role_code, user_id)
        return user

    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e


"""
                ADMIN ROUTES WHO CAN MANAGE ROLES
"""
# --- ROLE ENDPOINTS ---

@router.post("/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED)
def create_role(new_role: RoleCreate, db: Session = Depends(get_db)):
    """Create a new role."""
    try:
        role = role_ctrl.create_role(db, new_role)
        return role

    except RoleAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.get("/roles", response_model=list[RoleOut], status_code=status.HTTP_200_OK)
def read_roles(db: Session = Depends(get_db)):
    """Retrieve all roles."""

    try:
        roles = role_ctrl.get_roles(db)
        return roles

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.patch("/roles/{code}", response_model=RoleOut, status_code=status.HTTP_200_OK)
def update_role(code: str, role_in: RoleUpdate, db: Session = Depends(get_db)):
    """Update role."""
    try:
        updated = role_ctrl.update_role(db, code, role_in)
        return updated

    except RoleNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


@router.delete("/roles/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(code: str, db: Session = Depends(get_db)):
    """Update role."""
    try:
        if not role_ctrl.delete_role(db, code):
            raise HTTPException(status_code=404, detail="Role not found")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e


