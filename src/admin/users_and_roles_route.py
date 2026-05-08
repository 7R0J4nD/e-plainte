from typing import List, Optional

from datetime import date
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from core.permissions import Permissions
from core.services.role import RoleController
from core.services.permission_service import PermissionService
from core.schemas.role import RolePermissionsUpdate, PermissionsOut, RoleCreate, RoleUpdate, RoleOut, UserRoleUpdate

from core.dependencies import require_permissions
from core.exceptions import (
    UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException, RessourceNotFoundException,
    UnprocessableActionException
)

from src.users.controllers import UserController
from src.users.controllers import StaffController
from src.users.schemas import UserOut, PromoteToStaff, StaffProfileOut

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
"/users", dependencies=[Depends(require_permissions([Permissions.USER_MANAGE, Permissions.USER_READ]))],
    response_model=list[UserOut], status_code=status.HTTP_200_OK, tags=["Admin Users"],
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

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user's role !") from e


@router.get(
    "/staff", response_model=list[StaffProfileOut], status_code=status.HTTP_200_OK, tags=["Admin Staff"],
    dependencies=[Depends(require_permissions([Permissions.STAFF_MANAGE, Permissions.STAFF_READ]))],
)


@router.get(
    "/staff",
    response_model=list[StaffProfileOut],
    status_code=status.HTTP_200_OK,
    tags=["Admin Staff"],
    dependencies=[Depends(require_permissions([Permissions.STAFF_MANAGE, Permissions.STAFF_READ]))],
)
def list_staff_membership(
    db: Session = Depends(get_db),
    status_filter: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 20
):
    """
        Comments: \n
            Récupère la liste des membres du staff avec pagination et filtres. \n

        Args: \n
            db (Session): Session object for the database. \n
            status_filter (str): filter by status. \n
            start_date (date): filter by start date. \n
            end_date (date): filter by end date. \n
            skip (int): pagination skip. \n
            limit (int): pagination limit. \n

        Returns: \n
            staff (list[UserOut]): Staff list object. \n
        Raises: \n
            Exception: All other exception. \n
    """
    try:
        staff_members = StaffCtrl.list_staff(
            db,
            status=status_filter,
            start_date=start_date,
            end_date=end_date,
            skip=skip,
            limit=limit
        )
        return staff_members

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération du staff : {str(e)}"
        )from e


@router.post(
"/staff/{user_id}/promote", response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Staff"],
    dependencies=[Depends(require_permissions([Permissions.STAFF_MANAGE, Permissions.STAFF_CREATE]))],
)
def promote_user(user_id: str, data: PromoteToStaff, db: Session = Depends(get_db)):
    """
        Admin can promote a user who has staff profile and permission to simple user. \n
        Promote user create new staff profile and join it to the user. \n

        Args: \n
            db (Session): Session object for the database. \n
            user_id (str): User's id. \n
            data (PromoteToStaff): User's staff data. \n
        Returns: \n
            user (UserOut): User object. \n
        Raises: \n
            RessourceNotFoundException: User not found. \n
            Exception: All other exception. \n
    """
    updated_user = StaffCtrl.promote_to_staff(db, user_id, data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user


@router.post(
"/staff/{user_id}/demote", response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Staff"],
    dependencies=[Depends(require_permissions([Permissions.STAFF_MANAGE, Permissions.STAFF_UPDATE]))]
)
def demote_user(user_id: str, db: Session = Depends(get_db)):
    """
        Admin can demote a user who has staff profile and permission to simple user. \n
        Demote user delete a user staff profile and make it a simple user. \n

        Args: \n
            db (Session): Session object for the database. \n
            user_id (str): User's id. \n
        Returns: \n
            user (UserOut): User object. \n
        Raises: \n
            RessourceNotFoundException: User not found. \n
            Exception: All other exception. \n
    """
    updated_user = StaffCtrl.demote_from_staff(db, user_id)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user




"""
                ADMIN ROUTES WHO CAN MANAGE ROLES
                    --- ROLES ENDPOINTS ---
"""
@router.post(
"/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([Permissions.ROLE_MANAGE, Permissions.ROLE_CREATE]))],
)
async def create_role(new_role: RoleCreate, db: Session = Depends(get_db)):
    """
        Add roles. \n

        Args: \n
            db (Session): Session object for the database. \n
            new_role (RoleCreate): New role data. \n
        Returns: \n
            role (RoleOut): role object. \n
        Raises: \n
            RoleAlreadyExistsException: Role already exists. \n
            Exception: All other exception. \n
    """
    try:
        role = RoleCtrl.create_role(db, new_role)
        return role

    except RoleAlreadyExistsException as rae:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(rae)) from rae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create role !") from e


@router.get(
"/roles",  response_model=list[RoleOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([Permissions.ROLE_MANAGE, Permissions.ROLE_READ]))],
)
async def read_roles(db: Session = Depends(get_db)):
    """
        Retrieve all role. \n

        Args: \n
            db (Session): Session object for the database. \n
        Returns: \n
            role (RoleOut): role object. \n
        Raises: \n
            RoleAlreadyExistsException: Role already exists. \n
            Exception: All other exception. \n
    """
    try:
        roles = RoleCtrl.get_roles(db)
        return roles

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve roles !") from e


@router.patch(
"/roles/{role_code}", response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([Permissions.ROLE_MANAGE, Permissions.ROLE_UPDATE]))],
)
async def update_role(role_code: str, role_in: RoleUpdate, db: Session = Depends(get_db)):
    """
        Admin can update a role. \n

        Args: \n
            db (Session): Session object for the database. \n
            role_code (str): Role unique identifier. \n
            role_in (RoleUpdate): Role's new data. \n
        Returns: \n
            role (RoleOut): role object. \n
        Raises: \n
            RoleNotFoundException: Role not found. \n
            Exception: All other exception. \n
    """
    try:
        updated = RoleCtrl.update_role(db, role_code, role_in)
        return updated

    except RoleNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(rnf)) from rnf

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update role !") from e


@router.post(
"/roles/{role_code}/permissions", response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([
        Permissions.PERMISSION_MANAGE, Permissions.ROLE_MANAGE, Permissions.ROLE_UPDATE
    ]))],
)
async def assign_permissions_to_role(
        role_code: str,
        permissions_in: RolePermissionsUpdate,
        db: Session = Depends(get_db)
):
    """
        Comments: \n
            Admin or role with the necessary permissions can assign permissions to a role. \n
            Completely overrides the role's existing permissions. \n

        Args: \n
            db (Session): Session object for the database. \n
            role_code (str): Role unique identifier. \n
            permissions_in (RolePermissionsUpdate): Role's new permission data. \n
        Returns: \n
            role (RoleOut): role object. \n
        Raises: \n
            RoleNotFoundException: Role not found. \n
            Exception: All other exception. \n
    """
    try:
        updated = RoleCtrl.add_permissions_to_role(db, role_code, permissions_in)
        return updated

    except RoleNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(rnf)) from rnf

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to assign permission !") from e


@router.get(
"/roles/{role_code}/permissions", response_model=List[PermissionsOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([
        Permissions.PERMISSION_MANAGE, Permissions.ROLE_MANAGE, Permissions.ROLE_UPDATE
    ]))],
)
async def list_role_permissions(role_code: str, db: Session = Depends(get_db)):
    """
        Comments: \n
            Admin or role with the necessary permissions can read role permissions. \n

        Args: \n
            db (Session): Session object for the database. \n
            role_code (str): Role unique identifier. \n
        Returns: \n
            permission (List[PermissionOut]): permission list object. \n
        Raises: \n
            RoleNotFoundException: Role not found. \n
            Exception: All other exception. \n
    """
    try:
        permissions = RoleCtrl.get_role_permissions(db, role_code)
        return permissions

    except RoleNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve role's permissions !") from e


@router.delete(
"/roles/{role_code}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Roles"],
    dependencies=[Depends(require_permissions([Permissions.ROLE_MANAGE, Permissions.ROLE_DELETE]))],
)
async def delete_role(role_code: str, db: Session = Depends(get_db)):
    """
        Comments: \n
            Admin can delete a role. \n

        Args: \n
            db (Session): Session object for the database. \n
            role_code (str): Role unique identifier. \n
        Returns: \n
            role (RoleOut): role object. \n
        Raises: \n
            RoleNotFoundException: Role not found. \n
            Exception: All other exception. \n
    """
    try:
        if not RoleCtrl.delete_role(db, role_code):
            raise HTTPException(status_code=404, detail="Role not found")
        return None

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete role !") from e


@router.get(
"/permissions", status_code=status.HTTP_200_OK, response_model=List[PermissionsOut], tags=["Admin Permissions"],
    dependencies=[Depends(require_permissions([Permissions.PERMISSION_MANAGE, Permissions.PERMISSION_READ]))],
)
async def list_permissions(db: Session = Depends(get_db)):
    """
        Comments: \n
            List of permissions. \n

        Args: \n
            db (Session): Session object for the database. \n
        Returns: \n
            permission (PermissionsOut): List permission object. \n
        Raises: \n
            Exception: All other exception. \n
    """
    try:
        return PermissionCtrl.get_permissions(db)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve permissions !") from e
