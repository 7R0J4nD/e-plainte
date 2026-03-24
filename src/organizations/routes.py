from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from .controllers import OrganizationController
from .schemas import OrganizationOut, OrganizationCreate
from src.organizations.models import Organization

router = APIRouter()

@router.get("/", response_model=List[OrganizationOut])
def list_organizations(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    return OrganizationController.get_all(db)

@router.post("/", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
def create_organization(org_in: OrganizationCreate, db: Session = Depends(get_db)):
    """Créer un nouvel organe de gestion (Réservé aux admins en théorie)."""
    # Optionnel: vérifier si le code existe déjà
    return OrganizationController.create(db, org_in)

@router.get("/{org_id}", response_model=OrganizationOut)
def get_organization(org_id: int, db: Session = Depends(get_db)):
    """Récupérer les détails d'une organisation spécifique."""
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org