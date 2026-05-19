
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from core.permissions import Permissions
from core.services.role import RoleController
from core.services.permission_service import PermissionService
from core.schemas.role import UserRoleUpdate

from core.dependencies import require_permissions
from core.exceptions import (
    UserNotFoundException, RessourceNotFoundException,
    UnprocessableActionException
)

from src.users.controllers import UserController
from src.users.controllers import StaffController
from src.users.schemas import UserOut

router = APIRouter()

PermissionCtrl = PermissionService()
UserCtrl = UserController()
StaffCtrl = StaffController()
RoleCtrl = RoleController()



"""
                ADMIN ROUTES WHO CAN MANAGE USERS
                    --- USERS ENDPOINTS ---
"""
@router.get(
"", dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
    response_model=list[UserOut], status_code=status.HTTP_200_OK,
)
async def read_users(db: Session = Depends(get_db), is_active: bool = None, is_system_user: bool = None):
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
        users = UserCtrl.get_all_users(db, is_active, is_system_user)
        return users

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve users ! {str(e)}",
        ) from e


@router.get(
"/{user_id}", dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
    response_model=UserOut, status_code=status.HTTP_200_OK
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


@router.patch(
    "/{user_id}/role", response_model=UserOut, status_code=status.HTTP_200_OK,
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

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e

