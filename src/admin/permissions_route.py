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
                ADMIN ROUTES WHO CAN MANAGE Permissions
                    --- ROLES ENDPOINTS ---
"""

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
