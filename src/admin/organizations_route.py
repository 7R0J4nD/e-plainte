
from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.dependencies import require_permissions
from core.permissions import Permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate
from src.organizations.controllers import OrganizationController

from src.complaints.controllers import ComplaintController
from src.complaints.schemas import ComplaintOut, ComplaintStatus



router = APIRouter()

OrganizationCtrl = OrganizationController()
ComplaintCtrl = ComplaintController()


"""
                ADMIN ROUTES WHO CAN MANAGE ORGANIZATIONS
"""
@router.post(
"/organizations", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_CREATE]))],
    response_model=OrganizationOut, status_code=status.HTTP_201_CREATED, tags=["Admin Organizations"]
)
def create_organization(org_in: OrganizationCreate, db: Session = Depends(get_db)):
    """Créer un nouvel organe de gestion (Réservé aux admins en théorie)."""

    try:
        return OrganizationCtrl.create(db, org_in)

    except RessourceAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create organization !") from e


@router.get(
"/organizations", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ]))],
    response_model=List[OrganizationOut], tags=["Admin Organizations"], status_code=status.HTTP_200_OK
)
def list_organizations(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return OrganizationController.get_all(db)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organizations ! {str(e)}") from e


@router.get(
"/organizations/{org_id}/membership", tags=["Admin Organizations"], status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ, Permissions.USER_READ]))],
)
def list_organizations_staff_member(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les membres d'une organisation."""
    try:
        return OrganizationController.membership(db, org_id)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organization's staff members ! {str(e)}") from e


@router.get(
"/organizations/{org_id}", response_model=OrganizationOut, status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ]))], tags=["Admin Organizations"],
)
def get_organization(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les détails d'une organisation spécifique."""

    try:
        return OrganizationController.get_organization(db, org_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organization ! {str(e)}") from e


@router.patch(
"/organizations/{org_id}", response_model=OrganizationOut, status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_UPDATE]))], tags=["Admin Organizations"],
)
def update_organization(org_id: int, update_org: OrganizationUpdate, db: Session = Depends(get_db)):

    """Update organization."""
    try:
        updated = OrganizationCtrl.update_organization(db, org_id, update_org)
        return updated

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update organization ! {str(e)}") from e


@router.delete(
"/organizations/{org_id}", dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_DELETE]))],
    status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Organizations"]
)
def delete_organization(org_id: int, db: Session = Depends(get_db)):
    """Delete an organization"""
    try:
        if not OrganizationCtrl.delete_organization(db, org_id):
            raise HTTPException(status_code=404, detail="Organization not found !")
        return None

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete organization !") from e


@router.get(
"/organizations/{org_id}/complaints", response_model=List[ComplaintOut], tags=["Admin Organizations"],
    dependencies=[Depends(require_permissions([Permissions.ORG_MANAGE, Permissions.ORG_READ]))], status_code=status.HTTP_200_OK
)
def read_organization_complaints(
    org_id: int,
    c_status: Optional[ComplaintStatus] = Query(None, description="Filtrer par statut (PENDING, etc.)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Récupère la liste des plaintes pour une organisation spécifique.
    """
    try:
        return ComplaintCtrl.get_complaints_by_organization(
            db=db,
            organization_id=org_id,
            status=c_status,
            skip=skip,
            limit=limit
        )

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve organization's complaints ! {e}") from e

# ROUTE 2 : Récupérer les statistiques / le décompte des plaintes d'une organisation
@router.get("/organizations/{org_id}/complaints/stats", tags=["Admin Organizations"])
def read_organization_complaint_stats(
    organization_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère le nombre total de plaintes groupées par statut pour une organisation.
    """
    stats = ComplaintCtrl.get_complaint_counts_by_status(db=db, organization_id=organization_id)
    if not stats:
        return {"message": "Aucune plainte trouvée pour cette organisation", "data": {}}
    return {"organization_id": organization_id, "stats": stats}
