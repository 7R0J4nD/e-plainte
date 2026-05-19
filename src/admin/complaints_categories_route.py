from typing import List

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.permissions import Permissions
from core.database import get_db
from core.dependencies import require_permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

from src.auth.controllers import AuthController

from src.complaints.controllers import ComplaintCategoryController
from src.complaints.schemas import ComplaintCategoryCreate, ComplaintCategoryOut, ComplaintCategoryUpdate



router = APIRouter()


AuthCtrl = AuthController()
ComplaintCCtrl = ComplaintCategoryController()







"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
                  --- COMPLAINT CATEGORY ENDPOINTS ---
"""
# ============================================================
# ROUTES STATIC (spécifiques) - Déclarées EN PREMIER
# ============================================================

@router.post(
"", response_model=ComplaintCategoryOut, status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_CREATE]))],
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
"", response_model=List[ComplaintCategoryOut],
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


# ============================================================
# ROUTES DYNAMIQUES (avec paramètres) - Déclarées EN DERNIER
# ============================================================

@router.get(
    "/{complaint_cat_id}", response_model=ComplaintCategoryOut,
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_READ]))],
)
def get_complaint_category(complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.get_complaints_category(db=db, complaint_cat_id=complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint category ! {str(e)}") from e


@router.patch(
    "/{complaint_cat_id}",
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_UPDATE]))],
)
def update_complaint_category(c_category: ComplaintCategoryUpdate, complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.update_category(db, c_category, complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to update complaint category ! {str(e)}") from e


@router.delete(
    "/{complaint_cat_id}",
    dependencies=[Depends(require_permissions([Permissions.COMPLAINT_CAT_MANAGE, Permissions.COMPLAINT_CAT_DELETE]))],
)
def soft_delete_complaint_category(cat_complaint_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.delete_category(db, cat_complaint_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to delete complaint category ! {str(e)}") from e