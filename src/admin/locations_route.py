from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.permissions import Permissions
from core.dependencies import require_permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException

from src.auth.controllers import AuthController

from src.locations.schemas import (
    LocationCreate, LocationOut, LocationUpdate, LocationTreeOut, LocationTypeCreate, LocationTypeOut,
    LocationTypeUpdate
)
from src.locations.controllers import LocationController, LocationTypeController





router = APIRouter()

AuthCtrl = AuthController()
LocationCtrl = LocationController()
LocationTCtrl = LocationTypeController()




"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS TYPES
                   --- LOCATION TYPES ENDPOINTS ---
"""
@router.post(
"/locations-types",
    response_model=LocationTypeOut, status_code=status.HTTP_201_CREATED, tags=["Admin Locations Types"],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_TYPE_MANAGE, Permissions.LOCATION_TYPE_CREATE]))],
)
async def create_location_type(data: LocationTypeCreate, db: Session = Depends(get_db)):
    """
        Comments: \n
            Admin can create location type.\n

        Args: \n
            db (Session): Session object for the database. \n
            data (LocationTypeCreate): New location type. \n
        Returns: \n
            location (LocationTypeOut): location object.\n
        Raises: \n
            RessourceAlreadyExistsException: Location type already exist. \n
            Exception: All other exception. \n
    """
    try:
        return LocationTypeController.create(db, data)

    except RessourceAlreadyExistsException as rae:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(rae)) from rae

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create location type ! {str(e)}"
        ) from e


@router.get(
"/locations-types",
    response_model=List[LocationTypeOut], status_code=status.HTTP_200_OK, tags=["Admin Locations Types"],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_TYPE_MANAGE, Permissions.LOCATION_TYPE_READ]))],
)
async def get_location_types(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Récupère tous les types de localisations"""
    try:
        return LocationTCtrl.get_all(db, skip, limit, is_active)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve all location type ! {str(e)}"
        ) from e


@router.get(
"/locations-types/{type_id}",
    response_model=LocationTypeOut, status_code=status.HTTP_200_OK, tags=["Admin Locations Types"],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_TYPE_MANAGE, Permissions.LOCATION_TYPE_READ]))],
)
async def get_location_type(type_id: int, db: Session = Depends(get_db)):
    """Récupère un type de localisation par son ID"""
    try:
        return LocationTypeController.get_by_id(db, type_id)

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve location type ! {str(e)}"
        ) from e


@router.put(
    "/locations-types/types/{type_id}",
    response_model=LocationTypeOut, status_code=status.HTTP_200_OK, tags=["Admin Locations Types"],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_TYPE_MANAGE, Permissions.LOCATION_TYPE_UPDATE]))],
)
async def update_location_type(type_id: int, data: LocationTypeUpdate, db: Session = Depends(get_db)):
    """Met à jour un type de localisation"""

    try:
        updated = LocationTCtrl.update(db, type_id, data)
        return updated

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update location type ! {str(e)}"
        ) from e


@router.delete(
"/locations-types/types/{type_id}",
    status_code=status.HTTP_200_OK, tags=["Admin Locations Types"],
    dependencies=[Depends(require_permissions([Permissions.LOCATION_TYPE_MANAGE, Permissions.LOCATION_TYPE_DELETE]))],

)
async def delete_location_type(type_id: int, db: Session = Depends(get_db)):
    """Supprime un type de localisation (seulement s'il n'a pas de locations)"""

    try:
        return LocationTCtrl.soft_delete(db, type_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e

    except UnprocessableActionException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to delete location ! {str(e)}"
        ) from e




"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS
                     --- LOCATIONS ENDPOINTS ---
"""
@router.post(
"/locations",
    response_model=LocationOut, status_code=status.HTTP_201_CREATED, tags=["Admin Locations"],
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
"/locations",
    status_code=status.HTTP_201_CREATED, tags=["Admin Locations"], response_model=List[LocationOut],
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
"/locations/hierarchy",
    response_model=List[LocationTreeOut], status_code=status.HTTP_200_OK, tags=["Admin Locations"],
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
"/locations/{location_id}",
    response_model=LocationOut, status_code=status.HTTP_200_OK, tags=["Admin Locations"],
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
"/locations/{location_id}/children",
    response_model=List[LocationOut], status_code=status.HTTP_200_OK, tags=["Admin Locations"],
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
    "/locations/{location_id}",
    response_model=LocationOut, status_code=status.HTTP_200_OK, tags=["Admin Locations"],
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
    "/locations/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Locations"],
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
    "/locations/hard-deletion/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT, tags=["Admin Locations"],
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