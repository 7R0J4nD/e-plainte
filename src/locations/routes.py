from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from core.database import get_db
from src.locations.controllers import LocationTypeController, LocationController
from src.locations.schemas import (
    LocationTypeCreate, LocationTypeUpdate, LocationTypeOut,
    LocationCreate, LocationUpdate, LocationResponse, LocationTreeResponse
)




router = APIRouter()




@router.get("/types/", response_model=List[LocationTypeOut])
def get_location_types(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Récupère tous les types de localisations"""
    return LocationTypeController.get_all(db, skip, limit, is_active)

@router.get("/types/{type_id}", response_model=LocationTypeOut)
def get_location_type(type_id: int, db: Session = Depends(get_db)):
    """Récupère un type de localisation par son ID"""
    return LocationTypeController.get_by_id(db, type_id)

@router.put("/types/{type_id}", response_model=LocationTypeOut)
def update_location_type(type_id: int, data: LocationTypeUpdate, db: Session = Depends(get_db)):
    """Met à jour un type de localisation"""
    return LocationTypeController.update(db, type_id, data)

@router.delete("/types/{type_id}")
def delete_location_type(type_id: int, db: Session = Depends(get_db)):
    """Supprime un type de localisation (seulement s'il n'a pas de locations)"""
    return LocationTypeController.delete(db, type_id)

# ============ Locations Routes ============
@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(data: LocationCreate, db: Session = Depends(get_db)):
    """Crée une nouvelle localisation"""
    return LocationController.create(db, data)

@router.get("/", response_model=List[LocationResponse])
def get_locations(
    type_name: Optional[str] = Query(None, description="Filtrer par type (region, prefecture, etc.)"),
    type_level: Optional[int] = Query(None, ge=1, le=10, description="Filtrer par niveau"),
    parent_id: Optional[int] = Query(None, description="Filtrer par parent"),
    db: Session = Depends(get_db)
):
    """Récupère les localisations avec filtres"""
    if parent_id:
        return LocationController.get_by_parent(db, parent_id)
    elif type_name or type_level:
        return LocationController.get_all_by_type(db, type_name, type_level)
    else:
        # Par défaut, retourner les régions (niveau 1)
        return LocationController.get_all_by_type(db, type_level=1)

@router.get("/regions/", response_model=List[LocationResponse])
def get_regions(db: Session = Depends(get_db)):
    """Récupère toutes les régions"""
    return LocationController.get_regions(db)

@router.get("/regions/{region_id}/prefectures/", response_model=List[LocationResponse])
def get_prefectures_by_region(region_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les préfectures d'une région"""
    return LocationController.get_prefectures_by_region(db, region_id)

@router.get("/hierarchy/", response_model=List[LocationTreeResponse])
def get_hierarchy(location_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    Récupère la hiérarchie complète des localisations.
    Si location_id est fourni, retourne l'arbre à partir de cette location.
    Sinon, retourne toutes les racines (régions).
    """
    return LocationController.get_hierarchy(db, location_id)

@router.get("/{location_id}", response_model=LocationResponse)
def get_location(location_id: int, db: Session = Depends(get_db)):
    """Récupère une localisation par son ID"""
    return LocationController.get_by_id(db, location_id)

@router.get("/{location_id}/children/", response_model=List[LocationResponse])
def get_location_children(location_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les sous-localisations d'une location"""
    return LocationController.get_by_parent(db, location_id)

@router.put("/{location_id}", response_model=LocationResponse)
def update_location(location_id: int, data: LocationUpdate, db: Session = Depends(get_db)):
    """Met à jour une localisation"""
    return LocationController.update(db, location_id, data)

@router.delete("/{location_id}")
def delete_location(location_id: int, db: Session = Depends(get_db)):
    """Supprime une localisation (seulement si elle n'a pas d'enfants)"""
    return LocationController.delete(db, location_id)
