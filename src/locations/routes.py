from fastapi import APIRouter, Depends
from typing import List
from sqlalchemy.orm import Session
from core.database import get_db
from .controllers import GeographyController
from .schemas import RegionOut, PrefectureOut, CityOut, DistrictOut

router = APIRouter()

@router.get("/regions", response_model=List[RegionOut])
def list_regions(db: Session = Depends(get_db)):
    return GeographyController.get_regions(db)

@router.get("/regions/{region_id}/prefectures", response_model=List[PrefectureOut])
def list_prefectures(region_id: int, db: Session = Depends(get_db)):
    return GeographyController.get_prefectures_by_region(db, region_id)

@router.get("/prefectures/{pre_id}/cities", response_model=List[CityOut])
def list_cities(pre_id: int, db: Session = Depends(get_db)):
    return GeographyController.get_cities_by_prefecture(db, pre_id)

@router.get("/cities/{city_id}/districts", response_model=List[DistrictOut])
def list_districts(city_id: int, db: Session = Depends(get_db)):
    return GeographyController.get_districts_by_city(db, city_id)

