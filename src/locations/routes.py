from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from core.database import get_db
from src.locations.controllers import LocationTypeController, LocationController
from src.locations.schemas import (
    LocationTypeCreate, LocationTypeUpdate, LocationTypeOut,
    LocationCreate, LocationUpdate, LocationOut, LocationTreeResponse
)




router = APIRouter()





# ============ Locations Routes ============

@router.get("/regions/{region_id}/prefectures/", response_model=List[LocationOut])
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

@router.get("/{location_id}", response_model=LocationOut)
def get_location(location_id: int, db: Session = Depends(get_db)):
    """Récupère une localisation par son ID"""
    return LocationController.get_by_id(db, location_id)

@router.get("/{location_id}/children/", response_model=List[LocationOut])
def get_location_children(location_id: int, db: Session = Depends(get_db)):
    """Récupère toutes les sous-localisations d'une location"""
    return LocationController.get_by_parent(db, location_id)

@router.put("/{location_id}", response_model=LocationOut)
def update_location(location_id: int, data: LocationUpdate, db: Session = Depends(get_db)):
    """Met à jour une localisation"""
    return LocationController.update(db, location_id, data)

@router.delete("/{location_id}")
def delete_location(location_id: int, db: Session = Depends(get_db)):
    """Supprime une localisation (seulement si elle n'a pas d'enfants)"""
    return LocationController.delete(db, location_id)
