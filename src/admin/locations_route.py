from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.permissions import Permissions
from core.dependencies import require_permissions
from core.exceptions import RessourceNotFoundException, UnprocessableActionException

from src.locations.schemas import (
    LocationCreate, LocationOut, LocationUpdate, LocationTreeOut
)
from src.locations.controllers import LocationController





router = APIRouter()

LocationCtrl = LocationController()




"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS
                     --- LOCATIONS ENDPOINTS ---
"""
@router.post(
"",
    response_model=LocationOut, status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_CREATE]))],
)
async def create_location(new_location: LocationCreate, db: Session = Depends(get_db)):
    """Create a new location."""
    try:

        return LocationCtrl.create(db, new_location)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create location ! {str(e)}"
        ) from e


@router.get(
"",
    status_code=status.HTTP_201_CREATED, response_model=List[LocationOut],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_READ]))],
)
async def get_locations(
    type_name: Optional[str] = Query(None, description="Filter by type (eg. region, prefecture, etc.)"),
    type_level: Optional[int] = Query(None, ge=1, le=10, description="Filter by type location level (eg. 1, 2, 3)"),
    parent_id: Optional[int] = Query(None, description="Filter by parent (required parent_id)"),
    db: Session = Depends(get_db)
):
    """Récupère les localisations avec filtres"""
    try:
        if parent_id:
            return LocationController.get_by_parent(db, parent_id)
        elif type_name or type_level:
            return LocationController.get_all_by_type(db, type_name, type_level)
        else:
            # Par défaut, retourner les locations de niveau 1
            return LocationController.get_all_by_type(db, type_level=1)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve all locations ! {str(e)}"
        )from e


@router.get(
"/hierarchy",
    response_model=List[LocationTreeOut], status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_READ]))],
)
async def get_hierarchy(location_id: Optional[int] = None, db: Session = Depends(get_db)):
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


@router.get(
"/{location_id}",
    response_model=LocationOut, status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_READ]))],
)
async def get_location(location_id: int, db: Session = Depends(get_db)):
    """Récupère une localisation par son ID"""
    try:
        return LocationController.get_by_id(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve locations ! {str(e)}"
        )from e


@router.get(
"/{location_id}/children",
    response_model=List[LocationOut], status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_READ]))],
)
async def get_location_children(location_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les sous-localisations d'une location"""
    try:
        return LocationController.get_by_parent(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve children locations ! {str(e)}"
        )from e


@router.patch(
    "/{location_id}",
    response_model=LocationOut, status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_UPDATE]))],
)
async def update_location(location_id: int, update_data: LocationUpdate, db: Session = Depends(get_db)):

    try:
        updated = LocationCtrl.update(db, location_id, update_data)
        return updated

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update location ! {str(e)}"
        ) from e


@router.delete(
    "/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_DELETE]))],
)
async def soft_location_deletion(location_id: int, db: Session = Depends(get_db)):

    try:
        return LocationCtrl.soft_delete(db, location_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}"
        ) from e


@router.delete(
    "/hard-deletion/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permissions([Permissions.LOCATION_MANAGE, Permissions.LOCATION_DELETE]))])
async def hard_location_deletion(confirmation: bool, location_id: int, db: Session = Depends(get_db)):

    try:
        return LocationCtrl.hard_delete(db, location_id, confirmation)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}"
        ) from e