from sqlalchemy.orm import Session
from .models import Region, Prefecture, City, District
from .schemas import LocationCreate


class GeographyController:
    @staticmethod
    def get_regions(db: Session):
        return db.query(Region).all()

    @staticmethod
    def get_prefectures_by_region(db: Session, region_id: int):
        return db.query(Prefecture).filter(Prefecture.region_id == region_id).all()

    @staticmethod
    def get_cities_by_prefecture(db: Session, pre_id: int):
        return db.query(City).filter(City.pre_id == pre_id).all()

    @staticmethod
    def get_districts_by_city(db: Session, city_id: int):
        return db.query(District).filter(District.city_id == city_id).all()

    @staticmethod
    def create_location(db: Session, new_location: LocationCreate):
        pass