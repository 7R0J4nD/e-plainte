from typing import Optional

from datetime import date
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from core.permissions import Permissions
from core.dependencies import require_permissions

from src.users.controllers import StaffController
from src.users.schemas import UserOut, PromoteToStaff, StaffProfileOut

router = APIRouter()

StaffCtrl = StaffController()



"""
                ADMIN ROUTES WHO CAN MANAGE STAFF
                    --- STAFF ENDPOINTS ---
"""
@router.get(
    "",
    response_model=list[StaffProfileOut],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.STAFF_READ]))],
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
"/{user_id}/promote", response_model=UserOut, status_code=status.HTTP_200_OK,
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
"/{user_id}/demote", response_model=UserOut, status_code=status.HTTP_200_OK, tags=["Admin Staff"],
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

