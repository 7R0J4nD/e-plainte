from typing import List

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status

from core.database import get_db
from core.dependencies import require_permissions, require_role
from core.permissions import Permissions
from utilities.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

#from src.users.controllers import UserController, RoleController

from src.auth.controllers import AuthController



from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate, OrganizationCompetenceOut, OrganizationCompetenceCreate
from src.organizations.controllers import OrganizationController, CompetenceController

from src.complaints.controllers import ComplaintCategoryController

router = APIRouter()


AuthCtrl = AuthController()
OrganizationCtrl = OrganizationController()
ComplaintCCtrl = ComplaintCategoryController()









"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
"""
@router.post("/organizations", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_CREATE]))], response_model=OrganizationOut, status_code=status.HTTP_201_CREATED, tags=["Admin Organizations"])
def create_organization(org_in: OrganizationCreate, db: Session = Depends(get_db)):
    """Créer un nouvel organe de gestion (Réservé aux admins en théorie)."""

    try:
        return OrganizationCtrl.create(db, org_in)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create organization !") from e


@router.get("/organizations", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ]))], response_model=List[OrganizationOut], tags=["Admin Organizations"])
def list_organizations(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    return OrganizationController.get_all(db)


@router.post("/organizations/competences", response_model=OrganizationCompetenceOut, tags=["Admin Organizations Competences"])
def create_competence_rule(
    data: OrganizationCompetenceCreate,
    db: Session = Depends(get_db)
):
    """
    Définit quelle organisation gère quel type de plainte dans quelle zone.
    """
    return CompetenceController.assign_competence(db, data)


@router.get("/organizations/competences", response_model=List[OrganizationCompetenceOut], tags=["Admin Organizations Competences"])
def list_competence_rules(db: Session = Depends(get_db)):
    return CompetenceController.get_all_competences(db)


@router.delete("/organizations/competences/{competence_id}", status_code=204, tags=["Admin Organizations Competences"])
def remove_competence_rule(
    competence_id: int,
    db: Session = Depends(get_db)
):
    if not CompetenceController.delete_competence(db, competence_id):
        raise HTTPException(status_code=404, detail="Règle de compétence non trouvée")
    return None


@router.get("/organizations/{org_id}/membership", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ, Permissions.USER_READ]))], tags=["Admin Organizations"])
def list_organizations_staff_member(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les membres d'une organisation."""
    return OrganizationController.membership(db, org_id)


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

    except RessourceNotFoundException as e:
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











