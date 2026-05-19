from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Body, Query

from core.permissions import Permissions
from core.database import get_db
from core.dependencies import require_permissions, require_permission, get_current_user
from core.exceptions import UnprocessableActionException

from src.complaints.controllers import ComplaintController, FollowUpController
from src.complaints.models import ComplaintStatus
from src.complaints.schemas import ComplaintOut, ComplaintInput, FollowUpUpdate



router = APIRouter()


ComplaintCtrl = ComplaintController()
complaintFCtrl = FollowUpController()







"""
                ADMIN ROUTES WHO CAN MANAGE COMPLAINTS
                    --- COMPLAINT ENDPOINTS ---
"""
# ============================================================
# ROUTES STATIQUES (spécifiques) - Déclarées EN PREMIER
# ============================================================

# todo: PAGINATION POUR LES Plaintes
@router.get(
    "",
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_MANAGE, Permissions.COMPLAINT_READ]))],
    response_model=List[ComplaintOut], status_code=status.HTTP_200_OK, tags=["Admin Complaints"],
)
async def list_complaints(db: Session = Depends(get_db)):
    """
    Comments: \n
        Retrieve all complaints. \n

        Args: \n
            db (Session): Session object for the database. \n
        Returns: \n
            complaints (List[ComplaintOut]) : complaint list object. \n
        Raises: \n
            #RessourceAlreadyExistsException: Category already exist. \n
            Exception: All other exception. \n
    """
    try:
        return ComplaintCtrl.get_complaints(db)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve complaints ! \n {str(e)}"
        ) from e


@router.post(
    "", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED, tags=["Admin Complaints"],
    dependencies=[Depends(require_permission(Permissions.COMPLAINT_CREATE))]
)
async def create_auth_complaint(
    complaint_in: ComplaintInput,
    db: Session = Depends(get_db),
    current_staff_user = Depends(get_current_user)
):
    """
    Comments: \n
        Staff members may log a physical complaint submitted by an individual. \n

        Args: \n
            db (Session): Session object for the database. \n
            complaint_in (ComplaintCreate): new complaint data. \n

        Returns: \n
            complaints (List[ComplaintOut]) : complaint list object. \n
        Raises: \n
            #RessourceAlreadyExistsException: Category already exist. \n
            Exception: All other exception. \n
        """

    try:
        return ComplaintCtrl.create_complaint(
            db,
            complaint_in,
            current_staff_user
        )

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to create complaint ! {str(e)}") from e


@router.get(
    "/assigned", response_model=list[ComplaintOut], status_code=status.HTTP_200_OK, tags=["Admin Complaints"],
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_MANAGE, Permissions.COMPLAINT_READ]))]
)
def get_staff_member_assigned_complaints(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Complaint number by page"),
    complaint_status: Optional[ComplaintStatus] = Query(None, description="Filter by status (PENDING, IN_PROGRESS, etc.)"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Récupère la liste des plaintes assignées au membre du staff connecté.
    Possibilité de filtrer par statut.
    """
    try:
        complaints = ComplaintCtrl.staff_member_assigned_complaints(
            db=db,
            current_user=current_user,
            status=complaint_status,
            page=page,
            page_size=page_size
        )

        return complaints

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaints ! {str(e)}") from e


# ============================================================
# ROUTES DYNAMIQUES (avec paramètres) - Déclarées EN DERNIER
# ============================================================

@router.post(
    "/{complaint_id}/assign",
    response_model=ComplaintOut, status_code=status.HTTP_200_OK, tags=["Admin Complaints"],
    dependencies=[Depends(require_permission(Permissions.COMPLAINT_ASSIGN))]
)
def assign_complaint_followup_to_staff_members(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_staff_user = Depends(get_current_user),
    staff_members_id: list[str] = Body(..., embed=True)
):
    """
    Comments: \n
        Staff members may log a physical complaint submitted by an individual. \n

        Args: \n
            db (Session): Session object for the database. \n
            complaint_in (ComplaintCreate): new complaint data. \n

        Returns: \n
            complaints (List[ComplaintOut]) : complaint list object. \n
        Raises: \n
            #RessourceAlreadyExistsException: Category already exist. \n
            Exception: All other exception. \n  /complaints/{complaint_id}/assign
        """

    try:
        return ComplaintCtrl.assign_complaint_to_staff_members(
            db,
            complaint_id,
            current_staff_user,
            staff_members_id
        )

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to create complaint ! {str(e)}") from e


@router.patch(
"/{complaint_id}/follow-up", response_model=FollowUpUpdate, tags=["Admin Complaints"],
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_READ, Permissions.COMPLAINT_FOLLOW_UP]))],
)
def update_complaint_status_and_followup(
    complaint_id: int,
    data: FollowUpUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Permet à l'agent de remplir le dossier de suivi (conciliation, PV, clôture).
    """
    try:
        update_data = data.model_dump(exclude_unset=True)
        return complaintFCtrl.update_follow_up(db, complaint_id, update_data, current_user)

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to follow-up complaint ! {str(e)}") from e


