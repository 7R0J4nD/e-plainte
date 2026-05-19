from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Body, Query

from core.permissions import Permissions
from core.database import get_db
from core.dependencies import require_permissions, require_permission, get_current_user
from core.exceptions import UnprocessableActionException, RessourceNotFoundException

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
# ROUTES STATIC (spécifiques) - Déclarées EN PREMIER
# ============================================================

# todo: PAGINATION POUR LES Plaintes
@router.get(
    "",
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_READ]))],
    response_model=List[ComplaintOut], status_code=status.HTTP_200_OK,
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
    "", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED,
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
    "/unassigned-org",
    response_model=List[ComplaintOut],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_READ]))]
)
def get_unassigned_org_complaints(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Récupère les plaintes sans organisation assignée, triées par ordre chronologique (plus anciennes d'abord).
    """
    try:
        return ComplaintCtrl.get_unassigned_complaints(db, skip=skip, limit=limit)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve unassigned complaints: {str(e)}"
        ) from e


@router.get(
    "/staff/assigned-complaints", response_model=list[ComplaintOut], status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_READ]))]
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
# ROUTES DYNAMIC (avec paramètres)
# ============================================================

@router.post(
    "/{complaint_id}/assign-organization",
    response_model=ComplaintOut,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permission(Permissions.COMPLAINT_ASSIGN))]
)
def manually_assign_organization(
    complaint_id: int,
    organization_id: str = Body(..., embed=True),
    db: Session = Depends(get_db),
    current_staff_user = Depends(get_current_user)
):
    """
    Assigne manuellement une organisation à une plainte qui n'en a pas.
    """
    try:
        return ComplaintCtrl.manually_assign_organization(
            db,
            complaint_id,
            organization_id,
            current_staff_user
        )
    except RessourceNotFoundException as rnfe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnfe)) from rnfe
    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign organization: {str(e)}"
        ) from e



@router.post(
    "/{complaint_id}/assign",
    response_model=ComplaintOut, status_code=status.HTTP_200_OK,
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

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to create complaint ! {str(e)}") from e


@router.post(
    "/{complaint_id}/unassign", response_model=ComplaintOut, status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permission(Permissions.COMPLAINT_ASSIGN))]
)
def unassign_complaint_followup_from_staff_member(
        complaint_id: int,
        db: Session = Depends(get_db),
        current_staff_user=Depends(get_current_user),
        staff_member_id: str = Body(..., embed=True)
):
    """
    Comments: \n
        Remove a staff member assignment from a complaint. \n

        Args: \n
            db (Session): Session object for the database. \n
            complaint_id (int): ID of the complaint. \n
            staff_member_id (str): ID of the staff member to unassign. \n

        Returns: \n
            complaint (ComplaintOut): Updated complaint object. \n

        Raises: \n
            HTTPException 403: Unauthorized action. \n
            HTTPException 404: Complaint or assignment not found. \n
            HTTPException 400: Bad request. \n
            HTTPException 500: Internal server error. \n
    """

    try:
        return ComplaintCtrl.unassign_complaint_from_staff_member(
            db,
            complaint_id,
            current_staff_user,
            staff_member_id
        )

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(uae)) from uae

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to unassign staff member from complaint ! {str(e)}") from e


@router.patch(
"/{complaint_id}/follow-up", response_model=FollowUpUpdate,
    dependencies=[Depends(require_permissions([
        Permissions.COMPLAINT_READ,
        Permissions.COMPLAINT_UPDATE,
        Permissions.COMPLAINT_FOLLOW_UP
    ]))],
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


