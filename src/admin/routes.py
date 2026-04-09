from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from utilities.dependencies import require_role
from utilities.exceptions import (
    UserNotFoundException, RoleAlreadyExistsException, RoleNotFoundException, RessourceAlreadyExistsException,
    RessourceNotFoundException, UnprocessableActionException
)

#from src.users.controllers import UserController, RoleController

from src.auth.controllers import AuthController



from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate
from src.organizations.controllers import OrganizationController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintCategoryCreate, ComplaintCategoryOut, ComplaintCategoryUpdate



router = APIRouter()


AuthCtrl = AuthController()
OrganizationCtrl = OrganizationController()
ComplaintCCtrl = ComplaintCategoryController()










"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
"""
@router.post("/organizations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, status_code=status.HTTP_201_CREATED, tags=["Admin Organizations"])
def create_organization(org_in: OrganizationCreate, db: Session = Depends(get_db)):
    """Créer un nouvel organe de gestion (Réservé aux admins en théorie)."""

    try:
        return OrganizationCtrl.create(db, org_in)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create organization !") from e


@router.get("/organizations", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[OrganizationOut], tags=["Admin Organizations"])
def list_organizations(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    return OrganizationController.get_all(db)


@router.get("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, tags=["Admin Organizations"])
def get_organization(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les détails d'une organisation spécifique."""

    try:
        return OrganizationController.get_organization(db, org_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organization ! {str(e)}") from e


@router.patch("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], response_model=OrganizationOut, tags=["Admin Organizations"])
def update_organization(org_id: int, update_org: OrganizationUpdate, db: Session = Depends(get_db)):

    """Update organization."""
    try:
        updated = OrganizationCtrl.update_organization(db, org_id, update_org)
        return updated

    except RoleNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update organization ! {str(e)}") from e

@router.delete("/organizations/{org_id}", dependencies=[Depends(require_role(["ADMIN"]))], status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Organizations"])
def delete_organization(org_id: int, db: Session = Depends(get_db)):
    """Delete an organization"""
    try:
        if not OrganizationCtrl.delete_organization(db, org_id):
            raise HTTPException(status_code=404, detail="Organization not found !")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete organization !") from e




"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
                  --- COMPLAINT CATEGORY ENDPOINTS ---
"""

@router.post("/complaints/categories", dependencies=[Depends(require_role(["ADMIN"]))], status_code=status.HTTP_201_CREATED, tags=["Admin Complaints"])
def create_complaint_category(c_category: ComplaintCategoryCreate, db: Session = Depends(get_db)):
    """Créer un nouveau type de catégorie de plainte."""

    try:
        return ComplaintCCtrl.create_category(db, c_category)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create complaint category !") from e


@router.get("/complaints/categories", dependencies=[Depends(require_role(["ADMIN"]))], response_model=List[ComplaintCategoryOut], tags=["Admin Complaints"])
def list_complaint_categories(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les categories de plainte."""
    try:
        return ComplaintCCtrl.get_all_complaints_category(db=db)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint categories ! {str(e)}") from e


@router.get("/complaints/categories/{complaint_cat_id}", response_model=ComplaintCategoryOut, tags=["Admin Complaints"])
def get_complaint_category(complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.get_complaints_category(db=db, complaint_cat_id=complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint category ! {str(e)}") from e


@router.patch("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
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
@router.delete("/complaints/categories/{complaint_cat_id}", tags=["Admin Complaints"])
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

