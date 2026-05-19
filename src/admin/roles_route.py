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
                ADMIN ROUTES WHO CAN MANAGE ROLES
                    --- ROLES ENDPOINTS ---
"""
@router.post(
"", response_model=RoleOut, status_code=status.HTTP_201_CREATED, tags=["Admin Roles"],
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
"",  response_model=list[RoleOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"],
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
"/{role_code}", response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"],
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
"/{role_code}/permissions", response_model=RoleOut, status_code=status.HTTP_200_OK, tags=["Admin Roles"],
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
"/{role_code}/permissions", response_model=List[PermissionsOut], status_code=status.HTTP_200_OK, tags=["Admin Roles"],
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
"/{role_code}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Roles"],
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

