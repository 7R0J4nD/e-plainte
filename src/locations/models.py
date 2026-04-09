from sqlalchemy import Column, String, ForeignKey, Integer, Float, Boolean
from sqlalchemy.orm import relationship, backref, validates
from core.database import Base

from src.complaints.models import Complaint  # si tu as ce modèle


# todo: Ajouter ue table LocationType ou un champ Location type pour classer les locations par type.
# Second table avec des clés étrangères
# Ou un champ location type directement dans le model
"""
class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    level = Column(Integer, nullable=False)  # 1=Region, 2=Prefecture, etc.
    code = Column(String, nullable=True)  # Obligatoire par logique métier si level=1

    # Hiérarchie
    parent_id = Column(Integer, ForeignKey("locations.id"), nullable=True)

    # Détails géographiques (souvent pour le dernier niveau)
    neighborhood = Column(String, nullable=True)  # Quartier/Lieu-dit
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Relations
    sub_locations = relationship(
        "Location",
        backref=backref("parent", remote_side=[id]),
        cascade="all, delete-orphan"
    )

    # Pour le module Complaints/Staff
    complaints = relationship("Complaint", back_populates="location")
"""



class LocationType(Base):
    """Définit les types de localisations possibles (Région, Préfecture, Commune, etc.)"""
    __tablename__ = "location_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)  # slug: "region", "prefecture"
    name_fr = Column(String, nullable=True)  # "Région"
    #name_en = Column(String, nullable=True)  # "Region"
    level = Column(Integer, nullable=False, unique=True)  # 1, 2, 3, 4, 5
    code_prefix = Column(String(6), nullable=False, unique=True)  # "RG", "PF", "CM", "CT", "QT"
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    #display_order = Column(Integer, default=0)
    #metadata = Column(JSON, nullable=True)  # Pour stocker des infos supplémentaires

    # Relations
    locations = relationship("Location", back_populates="location_type", cascade="all, delete-orphan")

    @validates('code_prefix')
    def validate_code_prefix(self, key, value):
        if value:
            value = value.upper()

            if len(value) > 4:
                raise ValueError("The prefix code must not exceed 4 characters.")
        return value

    @validates('name')
    def validate_name(self, key, value):
        if value:
            value = value.lower()

        return value

    def __repr__(self):
        return f"<LocationType {self.name_fr} (level={self.level})>"



class Location(Base):
    __tablename__ = "locations"

    # --- Colonnes ---
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, nullable=False, index=True)

    # Type de localisation
    type_id = Column(Integer, ForeignKey("location_types.id"), nullable=False)

    # Hiérarchie
    parent_id = Column(Integer, ForeignKey("locations.id"), nullable=True, index=True)

    # Coordonnées géographiques
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # --- Relations ---
    # Relation vers le type de location
    location_type = relationship("LocationType", back_populates="locations")

    # Relation hiérarchique : parent <-> children
    parent = relationship(
        "Location",
        remote_side=[id],
        back_populates="children"
    )
    children = relationship(
        "Location",
        back_populates="parent",
        lazy="selectin"  # optimisation pour éviter N+1 queries
    )

    # Complaints
    complaints = relationship("Complaint", back_populates="location", lazy="selectin")

    # --- Validation ---
    @validates('code')
    def validate_code_prefix(self, key, value):
        if value:
            value = value.upper()
            if len(value) > 6:
                raise ValueError("The prefix code must not exceed 4 characters.")
        return value

    # --- Représentation ---
    def __repr__(self):
        type_name = self.location_type.name_fr if self.location_type else 'Unknown'
        return f"<Location {self.name} ({type_name})>"