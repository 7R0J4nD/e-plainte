from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

#from complaints.models import ComplaintStatus
from core.database import get_db
from utilities.dependencies import require_role
from utilities.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException

from src.auth.controllers import AuthController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintCategoryCreate, ComplaintCategoryOut, ComplaintCategoryUpdate, ComplaintOut



router = APIRouter()


AuthCtrl = AuthController()
ComplaintCCtrl = ComplaintCategoryController()
ComplaintCtrl = ComplaintController()






"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
                  --- COMPLAINT CATEGORY ENDPOINTS ---
"""

@router.post(
"/complaints/categories", dependencies=[Depends(require_role(["ADMIN"]))], response_model=ComplaintCategoryOut,
    status_code=status.HTTP_201_CREATED, tags=["Admin Complaints Categories"]
)
def create_complaint_category(c_category: ComplaintCategoryCreate, db: Session = Depends(get_db)):
    """
        Admin can create complaint category type.\n

        Args:
            db (Session): Session object for the database.
            c_category (ComplaintCategoryCreate): New complaint category type.\n
        Returns:
            complaint_category (ComplaintCategoryOut): complaint category object.\n
        Raises:
            RessourceAlreadyExistsException: Category already exist.
            Exception: All other exception.
    """
    try:
        return ComplaintCCtrl.create_category(db, c_category)

    except RessourceAlreadyExistsException as rae:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(rae)) from rae

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create complaint category !"
        ) from e


@router.get("/complaints/categories", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[ComplaintCategoryOut], tags=["Admin Complaints Categories"])
def list_complaint_categories(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les categories de plainte."""
    try:
        return ComplaintCCtrl.get_all_complaints_category(db=db)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint categories ! {str(e)}") from e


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






"""
                ADMIN ROUTES WHO CAN MANAGE COMPLAINTS
                    --- COMPLAINT ENDPOINTS ---
"""
@router.get(
"/complaints", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[ComplaintOut],
    status_code=status.HTTP_200_OK, tags=["Admin Complaints"]
)
def list_complaints(db: Session = Depends(get_db)):
    """
        Admin can read complaints.\n

        Args:
            db (Session): Session object for the database.
            #c_category (ComplaintCategoryCreate): New complaint category type.\n
        Returns:
            complaint_category (ComplaintCategoryOut): complaint category object.\n
        Raises:
            #RessourceAlreadyExistsException: Category already exist.
            Exception: All other exception.
    """
    try:
        return ComplaintCtrl.get_complaints(db)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve complaints !"
        ) from e
