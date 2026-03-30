from typing import Optional
from sqlalchemy.orm import Session
from utilities.exceptions import RessourceNotFoundException, UnprocessableActionException
from .models import Location
from .schemas import LocationCreate, LocationUpdate


class LocationController:
    @staticmethod
    def _validate_parent_level(db: Session, level: int, parent_id: Optional[int]):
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
    def _validate_no_children(db: Session, location_id: int):
        """
        Vérifie qu'une location n'a pas d'enfants avant suppression
        """
        children_count = db.query(Location).filter(
            Location.parent_id == location_id
        ).count()

        if children_count > 0:
            raise UnprocessableActionException(
                f"Cannot delete this location because it contains {children_count} sub-locations. "
                "Do you confirm permanent deletion ?"
            )

    @staticmethod
    def _build_hierarchy_tree(db: Session, location: Location):
        """
        Construit l'arbre hiérarchique récursivement
        """
        children = db.query(Location).filter(Location.parent_id == location.id).all()
        return {
            "id": location.id,
            "name": location.name,
            "level": location.level,
            "code": location.code,
            "neighborhood": location.neighborhood,
            "latitude": location.latitude,
            "longitude": location.longitude,
            "children": [LocationController._build_hierarchy_tree(db, child) for child in children]
        }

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
    def get_hierarchy(db: Session, location_id: Optional[int] = None):
        """
        Récupère la hiérarchie complète
        """
        if location_id:
            location = db.query(Location).filter(Location.id == location_id).first()
            if not location:
                raise RessourceNotFoundException("Location not found !")
            return LocationController._build_hierarchy_tree(db, location)
        else:
            # Récupérer toutes les racines (niveau 1)
            roots = db.query(Location).filter(Location.level == 1).all()
            return [LocationController._build_hierarchy_tree(db, root) for root in roots]


    @staticmethod
    def create(db: Session, data: LocationCreate):
        print("PARENT ID", data.parent_id)

        if data.level == 1:
            data.parent_id = None

        # Valider la cohérence des niveaux
        LocationController._validate_parent_level(db, data.level, data.parent_id)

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
        allowed_fields = {"name", "code", "neighborhood", "latitude", "longitude"}

        db_location = db.query(Location).filter(Location.id == location_id).first()
        if not db_location:
            raise RessourceNotFoundException("Location not found !")

        for key, value in data.model_dump(exclude_unset=True).items():
            if key in allowed_fields:
                setattr(db_location, key, value)

        db.commit()
        db.refresh(db_location)
        return db_location

    @staticmethod
    def soft_delete(db: Session, location_id: int):
        """
        Supprime une location si elle n'a pas d'enfants
        """
        db_location = db.query(Location).filter(Location.id == location_id).first()
        if not db_location:
            raise RessourceNotFoundException("Location not found !")

        LocationController._validate_no_children(db, location_id)

        db.delete(db_location)
        db.commit()
        return None

    @staticmethod
    def hard_delete(db: Session, location_id: int, confirmation: bool = False):
        db_location = db.query(Location).filter(Location.id == location_id).first()

        if not db_location:
            raise RessourceNotFoundException("Location not found !")

        if confirmation:
            db.delete(db_location)
            db.commit()

            return None

        raise UnprocessableActionException("Confirmation required !")
        #return {"message": "Confirmation required !"}