from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from utilities.exceptions import RessourceNotFoundException
from core.database import get_db
from src.locations.controllers import LocationController
from src.locations.schemas import LocationOut, LocationTreeOut




router = APIRouter()

LocationCtrl = LocationController()




@router.get("/hierarchy/", response_model=List[LocationTreeOut], status_code=status.HTTP_200_OK)
def get_hierarchy(location_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    Récupère la hiérarchie complète des localisations.
    Si location_id est fourni, retourne l'arbre à partir de cette location.
    Sinon, retourne toutes les racines (régions).
    """

    try:
        return LocationCtrl.get_hierarchy(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve locations hierarchy ! {str(e)}"
        )from e


@router.get("/{location_id}/children/", response_model=List[LocationOut], status_code=status.HTTP_200_OK)
def get_location_children(location_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les sous-localisations d'une location"""
    try:
        return LocationController.get_by_parent(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve locations hierarchy ! {str(e)}"
        )from e

