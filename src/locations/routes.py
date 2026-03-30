from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from utilities.exceptions import RessourceNotFoundException
from core.database import get_db
from .controllers import LocationController
from .schemas import LocationOut, LocationCreate, LocationUpdate, LocationTreeOut




router = APIRouter()





@router.post("/", response_model=LocationOut, status_code=201)
def create_location(data: LocationCreate, db: Session = Depends(get_db)):
    try:

        return LocationController.create(db, data)

    except RessourceNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create location ! {str(e)}"
        ) from e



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



@router.patch("/{location_id}", response_model=LocationOut)
def update_location(location_id: int, data: LocationUpdate, db: Session = Depends(get_db)):
    updated = LocationController.update(db, location_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Location not found")
    return updated

@router.delete("/{location_id}", status_code=204)
def delete_location(location_id: int, db: Session = Depends(get_db)):
    if not LocationController.delete(db, location_id):
        raise HTTPException(status_code=404, detail="Location not found")
    return None