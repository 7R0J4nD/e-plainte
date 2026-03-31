
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import Optional, List
from fastapi import HTTPException, status

from utilities.exceptions import (
    RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException
)
from src.locations.models import Location, LocationType
from src.locations.schemas import (
    LocationCreate, LocationUpdate, LocationTypeCreate, LocationTypeUpdate
)


class LocationTypeController:
    """Gestion des types de localisations"""

    @staticmethod
    def _validate_no_children(db: Session, location_id: int):
        """
        Vérifie qu'une location n'a pas d'enfants avant suppression
        """
        children_count = db.query(Location).filter(
            Location.type_id == location_id
        ).count()

        if children_count > 0:
            raise UnprocessableActionException(
                f"Cannot delete this location type because it contains {children_count} sub-locations. "
                "Do you confirm permanent deletion ?"
            )

    @staticmethod
    def create(db: Session, data: LocationTypeCreate):
        """Crée un nouveau type de localisation"""
        # Vérifier l'unicité du niveau
        existing = db.query(LocationType).filter(
            LocationType.level == data.level
        ).first()
        if existing:
            raise RessourceAlreadyExistsException(data.level)

        # Vérifier l'unicité du nom (slug)
        existing = db.query(LocationType).filter(
            LocationType.name == data.name
        ).first()
        if existing:
            raise RessourceAlreadyExistsException(data.name)

        location_type = LocationType(**data.model_dump())
        db.add(location_type)
        db.commit()
        db.refresh(location_type)
        return location_type

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None):
        """Récupère tous les types de localisations"""
        query = db.query(LocationType)
        if is_active is not None:
            query = query.filter(LocationType.is_active == is_active)

        types = query.order_by(LocationType.level).offset(skip).limit(limit).all()

        # Ajouter le compteur de locations
        for t in types:
            t.locations_count = db.query(Location).filter(Location.type_id == t.id).count()

        return types

    @staticmethod
    def get_by_id(db: Session, type_id: int):
        """Récupère un type par son ID"""
        location_type = db.query(LocationType).filter(LocationType.id == type_id).first()
        if not location_type:
            raise RessourceNotFoundException

        location_type.locations_count = db.query(Location).filter(
            Location.type_id == location_type.id
        ).count()

        return location_type

    @staticmethod
    def get_by_level(db: Session, level: int):
        """Récupère un type par son niveau"""
        location_type = db.query(LocationType).filter(LocationType.level == level).first()
        if not location_type:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucun type de localisation trouvé pour le niveau {level}"
            )
        return location_type

    @staticmethod
    def update(db: Session, type_id: int, data: LocationTypeUpdate):
        """Met à jour un type de localisation"""
        allowed_fields = {"name", "name_fr", "description", "code_prefix", "is_active"}
        location_type = LocationTypeController.get_by_id(db, type_id)
        location_type.locations_count = None

        if not location_type:
            raise RessourceNotFoundException("Location type not found !")


        for key, value in data.model_dump(exclude_unset=True).items():
            if key in allowed_fields:
                setattr(location_type, key, value)

        db.commit()
        db.refresh(location_type)
        return location_type

    @staticmethod
    def soft_delete(db: Session, type_id: int):
        """Supprime un type de localisation (seulement s'il n'a pas de locations)"""
        location_type = LocationTypeController.get_by_id(db, type_id)

        if not location_type:
            raise RessourceNotFoundException("Location type not found !")

        LocationTypeController._validate_no_children(db, type_id)

        db.delete(location_type)
        db.commit()
        return None


class LocationController:
    """Gestion des localisations"""

    @staticmethod
    def validate_parent_level(db: Session, type_id: int, parent_id: Optional[int]):
        """
        Valide que le parent a le niveau (level - 1)
        """
        # Récupérer le type de la localisation à créer
        location_type = db.query(LocationType).filter(LocationType.id == type_id).first()
        if not location_type:
            raise RessourceNotFoundException("Location type not found !")

        if parent_id is None:
            # Seul le niveau 1 peut ne pas avoir de parent
            if location_type.level != 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Une {location_type.name_fr} (niveau {location_type.level}) doit avoir un parent."
                )
            return None

        # Récupérer la location parente avec son type
        parent = db.query(Location).options(joinedload(Location.location_type)).filter(
            Location.id == parent_id
        ).first()

        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La location parente avec l'ID {parent_id} n'existe pas."
            )

        # Vérifier la continuité des niveaux
        expected_parent_level = location_type.level - 1
        if parent.location_type.level != expected_parent_level:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Une {location_type.name_fr} doit avoir un parent de niveau {expected_parent_level}. "
                    f"Le parent fourni est une {parent.location_type.name_fr} (niveau {parent.location_type.level})."
                )
            )

        return parent

    @staticmethod
    def validate_code_uniqueness(db: Session, type_id: int, code: str, exclude_id: Optional[int] = None):
        """Vérifie l'unicité du code pour un type donné"""
        if not code:
            return

        query = db.query(Location).filter(
            Location.type_id == type_id,
            Location.code == code
        )

        if exclude_id:
            query = query.filter(Location.id != exclude_id)

        existing = query.first()
        if existing:
            location_type = db.query(LocationType).filter(LocationType.id == type_id).first()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Le code '{code}' est déjà utilisé pour une {location_type.name_fr}."
            )

    @staticmethod
    def create(db: Session, data: LocationCreate):
        """Crée une nouvelle location avec validation de la hiérarchie"""
        # Valider la cohérence des niveaux
        LocationController.validate_parent_level(db, data.type_id, data.parent_id)

        # Vérifier l'unicité du code
        LocationController.validate_code_uniqueness(db, data.type_id, data.code)

        # Créer la location
        location = Location(**data.model_dump())
        db.add(location)
        db.commit()
        db.refresh(location)

        # Charger les relations pour la réponse
        return db.query(Location).options(
            joinedload(Location.location_type),
            joinedload(Location.parent).joinedload(Location.location_type)
        ).filter(Location.id == location.id).first()

    @staticmethod
    def get_by_id(db: Session, location_id: int):
        """Récupère une location par son ID"""
        location = db.query(Location).options(
            joinedload(Location.location_type),
            joinedload(Location.parent).joinedload(Location.location_type)
        ).filter(Location.id == location_id).first()

        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Location non trouvée."
            )

        return location

    @staticmethod
    def get_all_by_type(db: Session, type_name: str = None, type_level: int = None):
        """
        Récupère toutes les locations d'un type spécifique.
        Exemple: toutes les régions, toutes les préfectures, etc.
        """
        query = db.query(Location).options(joinedload(Location.location_type))

        if type_name:
            location_type = db.query(LocationType).filter(
                LocationType.name == type_name,
                LocationType.is_active == True
            ).first()
            if not location_type:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Type de localisation '{type_name}' non trouvé"
                )
            query = query.filter(Location.type_id == location_type.id)

        elif type_level:
            location_type = db.query(LocationType).filter(
                LocationType.level == type_level,
                LocationType.is_active == True
            ).first()
            if not location_type:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Aucun type trouvé pour le niveau {type_level}"
                )
            query = query.filter(Location.type_id == location_type.id)

        return query.order_by(Location.name).all()

    @staticmethod
    def get_by_parent(db: Session, parent_id: int):
        """Récupère toutes les sous-localisations d'un parent"""
        parent = LocationController.get_by_id(db, parent_id)

        children = db.query(Location).options(
            joinedload(Location.location_type)
        ).filter(Location.parent_id == parent_id).order_by(Location.name).all()

        return children

    @staticmethod
    def get_hierarchy(db: Session, location_id: Optional[int] = None):
        """
        Récupère la hiérarchie complète.
        Si location_id est fourni, retourne l'arbre à partir de cette location.
        Sinon, retourne toutes les racines (niveau 1).
        """
        if location_id:
            location = LocationController.get_by_id(db, location_id)
            return LocationController._build_hierarchy_tree(db, location)
        else:
            # Récupérer le type de niveau 1
            root_type = db.query(LocationType).filter(LocationType.level == 1).first()
            if not root_type:
                return []

            roots = db.query(Location).options(
                joinedload(Location.location_type)
            ).filter(Location.type_id == root_type.id).order_by(Location.name).all()

            return [LocationController._build_hierarchy_tree(db, root) for root in roots]

    @staticmethod
    def get_regions(db: Session):
        """Raccourci pour récupérer toutes les régions"""
        return LocationController.get_all_by_type(db, type_name="region")

    @staticmethod
    def get_prefectures_by_region(db: Session, region_id: int):
        """Récupère toutes les préfectures d'une région"""
        # Vérifier que la région existe
        region = LocationController.get_by_id(db, region_id)

        # Récupérer le type préfecture (niveau 2)
        prefecture_type = db.query(LocationType).filter(LocationType.level == 2).first()
        if not prefecture_type:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Type 'préfecture' non trouvé"
            )

        prefectures = db.query(Location).options(
            joinedload(Location.location_type)
        ).filter(
            Location.type_id == prefecture_type.id,
            Location.parent_id == region_id
        ).order_by(Location.name).all()

        return prefectures

    @staticmethod
    def _build_hierarchy_tree(db: Session, location: Location):
        """
        Construit l'arbre hiérarchique récursivement
        """
        # Récupérer les enfants avec leurs types
        children = db.query(Location).options(
            joinedload(Location.location_type)
        ).filter(Location.parent_id == location.id).order_by(Location.name).all()

        from src.locations.schemas import LocationTreeResponse

        return LocationTreeResponse(
            id=location.id,
            name=location.name,
            code=location.code,
            location_type=location.location_type,
            neighborhood=location.neighborhood,
            latitude=location.latitude,
            longitude=location.longitude,
            metadata=location.metadata,
            children=[LocationController._build_hierarchy_tree(db, child) for child in children]
        )

    @staticmethod
    def update(db: Session, location_id: int, data: LocationUpdate):
        """Met à jour une location"""
        location = LocationController.get_by_id(db, location_id)

        # Vérifier l'unicité du code si modifié
        if data.code and data.code != location.code:
            LocationController.validate_code_uniqueness(
                db, location.type_id, data.code, location_id
            )

        # Mettre à jour les champs
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(location, key, value)

        db.commit()
        db.refresh(location)

        return LocationController.get_by_id(db, location_id)

    @staticmethod
    def delete(db: Session, location_id: int):
        """Supprime une location si elle n'a pas d'enfants"""
        location = LocationController.get_by_id(db, location_id)

        # Vérifier s'il y a des enfants
        children_count = db.query(Location).filter(Location.parent_id == location_id).count()
        if children_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Impossible de supprimer cette location car elle a {children_count} sous-localisation(s)."
            )

        db.delete(location)
        db.commit()
        return {"message": "Location supprimée avec succès"}