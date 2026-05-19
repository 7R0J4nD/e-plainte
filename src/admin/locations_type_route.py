from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.permissions import Permissions
from core.dependencies import require_permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException

from src.locations.schemas import LocationTypeCreate, LocationTypeOut, LocationTypeUpdate
from src.locations.controllers import LocationTypeController





router = APIRouter()

LocationTCtrl = LocationTypeController()




"""
                ADMIN ROUTES WHO CAN MANAGE LOCATIONS TYPES
                   --- LOCATION TYPES ENDPOINTS ---
"""
@router.post(
"/locations-types",
    response_model=LocationTypeOut, status_code=status.HTTP_201_CREATED,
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
    response_model=List[LocationTypeOut], status_code=status.HTTP_200_OK,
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
    response_model=LocationTypeOut, status_code=status.HTTP_200_OK,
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
    response_model=LocationTypeOut, status_code=status.HTTP_200_OK,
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
    status_code=status.HTTP_200_OK,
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
