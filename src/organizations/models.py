from sqlalchemy import Column, String, ForeignKey, Integer, Text, Interval
from sqlalchemy.orm import relationship
from core.database import Base





class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    code = Column(String, unique=True, index=True)  # ex: PN-DG (Police Nationale - Direction Générale)
    description = Column(Text, nullable=True)
    resolution_time = Column(Interval, nullable=False)

    # --- HIÉRARCHIE ORGANISATIONNELLE ---
    # Auto-référence (identique à ton idée, mais avec la syntaxe moderne)
    parent_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)

    # --- LOCALISATION DYNAMIQUE ---
    # On remplace region_id et prefecture_id par un lien vers l'arbre Location
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)

    # Relations
    parent = relationship("Organization", remote_side=[id], backref="sub_organizations")
    location = relationship("Location")
    staff_members = relationship("Staff", back_populates="organization")

    # Pour l'assignation automatique (Lien vers les compétences métiers)
    competences = relationship("OrganizationCompetence", back_populates="organization")


class OrganizationCompetence(Base):
    __tablename__ = "organization_competences"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("complaint_categories.id"), nullable=False)
    label = Column(String, unique=True, nullable=False)

    # Cette organisation gère cette sous-catégorie spécifiquement dans ce lieu (et ses enfants)
    # Si location_id est NULL, c'est une compétence Nationale.
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)

    organization = relationship("Organization", back_populates="competences")
    category = relationship("ComplaintCategory", back_populates="competences")
    location = relationship("Location")

