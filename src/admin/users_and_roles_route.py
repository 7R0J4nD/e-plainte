from typing import List

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from core.permissions import Permissions
from utilities.dependencies import require_role, require_permissions
from utilities.exceptions import (
    UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException, RessourceNotFoundException
)

from src.users.schemas import UserOut, RoleOut, RoleCreate, RoleUpdate, PromoteToStaff, UserRoleUpdate, UserRoleOut
from src.users.controllers import UserController, RoleController




router = APIRouter()

UserCtrl = UserController()
RoleCtrl = RoleController()



"""
                ADMIN ROUTES WHO CAN MANAGE USERS
                    --- LOCATIONS ENDPOINTS ---
"""
@router.get(
"/users", dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
    response_model=list[UserOut], status_code=status.HTTP_200_OK, tags=["Admin Users"],
)
async def read_users(db: Session = Depends(get_db), is_active: bool = None):
    """
        Retrieve all users. \n

        Args: \n
            db (Session): Session object for the database. \n
            is_active (bool): User status filter, is active or not. \n
        Returns: \n
            List[UserOut]: List of users. \n
        Raises: \n
            Exception: All internal error. \n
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
"/users/{user_id}", dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
    response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Users"]
)
async def read_user(db: Session = Depends(get_db), user_id: str = None):
    """
        Retrieve user by id. \n

        Args: \n
            db (Session): Session object for the database. \n
            user_id (str): User's id. \n
        Returns: \n
            user (UserOut): User object. \n
        Raises: \n
            RessourceNotFoundException: User not found. \n
            Exception: All other exception. \n
    """
    try:
        user = UserCtrl.get_user_by_identifier(db, user_id=user_id)
        if not user:
            raise RessourceNotFoundException
        return user

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve user ! {str(e)}") from e


@router.get(
"/users/{user_id}/role", response_model=UserRoleOut, status_code=status.HTTP_200_OK, tags=["Admin Users"],
    dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
)
async def read_user_role(db: Session = Depends(get_db), user_id: str = None):
    """
        Retrieve user by id and return user's role. \n

        Args: \n
            db (Session): Session object for the database. \n
            user_id (str): User's id. \n
        Returns: \n
            Role (UserRoleOut): User role object. \n
        Raises: \n
            RessourceNotFoundException: User not found. \n
            Exception: All other exception. \n
    """
    try:
        return UserCtrl.retrieve_user_role(db, user_id)

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve user's role ! {str(e)}") from e


@router.patch(
    "/users/{user_id}/role", response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Users"],
    dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_UPDATE]))]
)
async def update_user_role(
        user_id: str,
        new_role_code: UserRoleUpdate,
        db: Session = Depends(get_db)
):
    """
        Admin can update user's role. \n
        Default role [ADMIN AGENT USER]. \n

        Args: \n
            db (Session): Session object for the database. \n
            user_id (str): User's id. \n
            new_role_code (UserRoleUpdate): User's new role data. \n
        Returns: \n
            user (UserOut): User object. \n
        Raises: \n
            RessourceNotFoundException: User not found. \n
            Exception: All other exception. \n
    """
    try:
        user = RoleCtrl.update_users_role(db, new_role_code.role, user_id)
        return user

    except UserNotFoundException as unf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=str(unf)) from unf

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e


@router.post(
"/users/{user_id}/promote", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserOut,
    status_code=status.HTTP_200_OK, tags=["Admin Staff"]
)
def promote_user(user_id: str, data: PromoteToStaff, db: Session = Depends(get_db)):
    """
        Admin can promote a user who has staff profile and permission to simple user.
        Promote user create new staff profile and join it to the user.

        Args:
            db (Session): Session object for the database.
            user_id (str): User's id.
            data (PromoteToStaff): User's staff data.
        Returns:
            user (UserOut): User object.
        Raises:
            RessourceNotFoundException: User not found.
            Exception: All other exception.
    """
    updated_user = UserController.promote_to_staff(db, user_id, data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user

@router.post(
"/users/{user_id}/demote", dependencies=[Depends(require_role(["ADMIN"]))], response_model=UserOut,
    status_code=status.HTTP_200_OK, tags=["Admin Staff"]
)
def demote_user(user_id: str, db: Session = Depends(get_db)):
    """
        Admin can demote a user who has staff profile and permission to simple user.
        Demote user delete a user staff profile and make it a simple user.

        Args:
            db (Session): Session object for the database.
            user_id (str): User's id.
        Returns:
            user (UserOut): User object.
        Raises:
            RessourceNotFoundException: User not found.
            Exception: All other exception.
    """
    updated_user = UserController.demote_from_staff(db, user_id)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user





"""
                ADMIN ROUTES WHO CAN MANAGE ROLES
                    --- ROLES ENDPOINTS ---
"""

@router.post(
"/roles", dependencies=[Depends(require_role(["ADMIN"]))], response_model=RoleOut,
    status_code=status.HTTP_201_CREATED, tags=["Admin Roles"]
)
async def create_role(new_role: RoleCreate, db: Session = Depends(get_db)):
    """
        Add roles.

        Args:
            db (Session): Session object for the database.
            new_role (RoleCreate): New role data.
        Returns:
            role (RoleOut): role object.
        Raises:
            RoleAlreadyExistsException: Role already exists.
            Exception: All other exception.
    """
    try:
        role = RoleCtrl.create_role(db, new_role)
        return role

    except RoleAlreadyExistsException as rae:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(rae)) from rae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create role !") from e


@router.get(
"/roles",dependencies=[Depends(require_role(["ADMIN"]))], response_model=list[RoleOut],
    status_code=status.HTTP_200_OK, tags=["Admin Roles"]
)
async def read_roles(db: Session = Depends(get_db)):
    """
        Retrieve all role.

        Args:
            db (Session): Session object for the database.
        Returns:
            role (RoleOut): role object.
        Raises:
            RoleAlreadyExistsException: Role already exists.
            Exception: All other exception.
    """

    try:
        roles = RoleCtrl.get_roles(db)
        return roles

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve roles !") from e


@router.patch(
"/roles/{code}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=RoleOut,
    status_code=status.HTTP_200_OK, tags=["Admin Roles"]
)
async def update_role(code: str, role_in: RoleUpdate, db: Session = Depends(get_db)):
    """
        Admin can update a role.

        Args:
            db (Session): Session object for the database.
            code (str): Role unique identifier.
            role_in (RoleUpdate): Role's new data.
        Returns:
            role (RoleOut): role object.
        Raises:
            RoleNotFoundException: Role not found.
            Exception: All other exception.
    """
    try:
        updated = RoleCtrl.update_role(db, code, role_in)
        return updated

    except RoleNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update role !") from e


@router.delete(
"/roles/{code}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin Roles"]
)
async def delete_role(code: str, db: Session = Depends(get_db)):
    """
        Admin can delete a role.

        Args:
            db (Session): Session object for the database.
            code (str): Role unique identifier.
        Returns:
            role (RoleOut): role object.
        Raises:
            RoleNotFoundException: Role not found.
            Exception: All other exception.
    """
    try:
        if not RoleCtrl.delete_role(db, code):
            raise HTTPException(status_code=404, detail="Role not found")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user !") from e



