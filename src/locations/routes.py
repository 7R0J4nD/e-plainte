from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from utilities.exceptions import RessourceNotFoundException
from core.database import get_db
from .controllers import LocationController
from .schemas import LocationOut, LocationCreate, LocationUpdate, LocationTreeOut




router = APIRouter()




@router.get("/", response_model=List[LocationOut])
def read_locations(
    level: Optional[int] = None,
    parent_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Liste les lieux avec filtres optionnels (niveau ou parent)."""
    return LocationController.get_all(db, level, parent_id)

@router.get("/{location_id}/tree", response_model=LocationTreeOut)
def read_location_tree(location_id: int, db: Session = Depends(get_db)):
    """Récupère un lieu et toute son arborescence enfant."""
    loc = LocationController.get_by_id(db, location_id)
    if not loc:
        raise HTTPException(status_code=404, detail="Location not found")
    return loc
