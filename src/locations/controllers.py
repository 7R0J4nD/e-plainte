from typing import Optional
from sqlalchemy.orm import Session
from utilities.exceptions import RessourceNotFoundException
from .models import Location
from .schemas import LocationCreate, LocationUpdate


class LocationController:
    @staticmethod
    def validate_parent_level(db: Session, level: int, parent_id: Optional[int]):
        """
        Valide que le parent a le niveau (level - 1)
        """
        if parent_id is None:
            return

        from src.locations.models import Location

        parent = db.query(Location).filter(Location.id == parent_id).first()
        if not parent:
            raise ValueError(f"Parent location with id {parent_id} does not exist")

        expected_parent_level = level - 1
        if parent.level != expected_parent_level:
            raise ValueError(
                f"Une location de niveau {level} doit avoir un parent de niveau {expected_parent_level}. "
                f"Le parent fourni (id={parent_id}) est de niveau {parent.level}."
            )

    @staticmethod
    def get_all(db: Session, level: int = None, parent_id: int = None):
        query = db.query(Location)
        if level:
            query = query.filter(Location.level == level)
        if parent_id:
            query = query.filter(Location.parent_id == parent_id)
        return query.all()

    @staticmethod
    def get_by_id(db: Session, location_id: int):
        return db.query(Location).filter(Location.id == location_id).first()

    @staticmethod
    def create(db: Session, data: LocationCreate):
        print("PARENT ID", data.parent_id)

        if data.level == 1:
            data.parent_id = None

        # Valider la cohérence des niveaux
        LocationController.validate_parent_level(db, data.level, data.parent_id)

        # Vérification si le parent existe si parent_id est fourni
        if data.parent_id:
            if not LocationController.get_by_id(db, data.parent_id):
                raise RessourceNotFoundException("Parent location not found !")

        db_location = Location(**data.model_dump())
        db.add(db_location)
        db.commit()
        db.refresh(db_location)
        return db_location

    @staticmethod
    def update(db: Session, location_id: int, data: LocationUpdate):
        db_location = db.query(Location).filter(Location.id == location_id).first()
        if not db_location:
            return None

        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(db_location, key, value)

        db.commit()
        db.refresh(db_location)
        return db_location

    @staticmethod
    def delete(db: Session, location_id: int):
        db_location = db.query(Location).filter(Location.id == location_id).first()
        if db_location:
            db.delete(db_location)
            db.commit()
            return True
        return False