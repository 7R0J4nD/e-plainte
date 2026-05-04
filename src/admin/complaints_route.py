from typing import List

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Body

from core.permissions import Permissions
from core.database import get_db
from core.dependencies import require_permissions, require_permission, get_current_user
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException

from src.auth.controllers import AuthController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintCategoryCreate, ComplaintCategoryOut, ComplaintCategoryUpdate, ComplaintOut, ComplaintInput



router = APIRouter()


AuthCtrl = AuthController()
ComplaintCCtrl = ComplaintCategoryController()
ComplaintCtrl = ComplaintController()







"""
                ADMIN ROUTES WHO CAN MANAGE COMPLAINTS
                    --- COMPLAINT ENDPOINTS ---
"""
# todo: PAGINATION POUR LES Plaintes
@router.get(
"/complaints",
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
"/complaints", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED, tags=["Admin Complaints"],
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


@router.post(
"/complaints/{complaint_id}/assign",
    response_model=ComplaintOut, status_code=status.HTTP_200_OK, tags=["Admin Complaints"],
    dependencies=[Depends(require_permissions(Permissions.COMPLAINT_ASSIGN))]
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

"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
                  --- COMPLAINT CATEGORY ENDPOINTS ---
"""
@router.post(
"/complaints/categories", response_model=ComplaintCategoryOut, status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_CREATE]))],
    tags=["Admin Complaints Categories"],
)
def create_complaint_category(c_category: ComplaintCategoryCreate, db: Session = Depends(get_db)):
    """
        Comments: \n
            Admin can create complaint category type.\n

        Args: \n
            db (Session): Session object for the database. \n
            c_category (ComplaintCategoryCreate): New complaint category type.\n
        Returns: \n
            complaint_category (ComplaintCategoryOut): complaint category object.\n
        Raises: \n
            RessourceAlreadyExistsException: Category already exist. \n
            Exception: All other exception. \n
    """
    try:
        return ComplaintCCtrl.create_category(db, c_category)

    except RessourceAlreadyExistsException as rae:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(rae)) from rae

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create complaint category !"
        ) from e


@router.get(
"/complaints/categories", response_model=List[ComplaintCategoryOut], tags=["Admin Complaints Categories"],
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_READ]))],
)
def list_complaint_categories(db: Session = Depends(get_db)):
    """
        Comments: \n
            Retrieve all complaint category type.\n

        Args: \n
            db (Session): Session object for the database. \n
        Returns: \n
            complaint_categories (List[ComplaintCategoryOut]): complaint categories object.\n
        Raises: \n
            Exception: All other exception. \n
        """
    try:
        return ComplaintCCtrl.get_all_complaints_category(db=db)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve complaint categories ! {str(e)}"
        ) from e


@router.get("/complaints/categories/{complaint_cat_id}", response_model=ComplaintCategoryOut, tags=["Admin Complaints Categories"])
def get_complaint_category(complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.get_complaints_category(db=db, complaint_cat_id=complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint category ! {str(e)}") from e


@router.patch("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints Categories"])
def update_complaint_category(c_category: ComplaintCategoryUpdate, complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.update_category(db, c_category, complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to update complaint category ! {str(e)}") from e


# todo: verifier si children ne pas autoriser la suppression et renvoyer au hard suppression
@router.delete("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints Categories"])
def soft_delete_complaint_category(cat_complaint_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.delete_category(db, cat_complaint_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to delete complaint category ! {str(e)}") from e

# todo : hard delete
"""
@router.delete("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
def hard_delete_complaint_category(db: Session = Depends(get_db)):
    #Récupérer la liste de tous les organes de gestion.
    return {'success': []}
"""

