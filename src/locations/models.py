from sqlalchemy import Column, String, ForeignKey, Integer, Float
from sqlalchemy.orm import relationship, backref
from core.database import Base


# todo: Ajouter ue table LocationType ou un champ Location type pour classer les locations par type.
# Second table avec des clés étrangères
# Ou un champ location type directement dans le model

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

