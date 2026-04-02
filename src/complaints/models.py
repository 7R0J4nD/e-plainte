from sqlalchemy import Column, String, ForeignKey, Integer, Text, DateTime, Enum, func
from sqlalchemy.orm import relationship, validates
import enum
from core.database import Base




class ComplaintCategory(Base):
    __tablename__ = "complaint_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    score = Column(Integer, nullable=False)

    subcategories = relationship("ComplaintSubCategory", back_populates="category", cascade="all, delete-orphan")

    @validates('name')
    def validate_name(self, key, value):
        if value:
            value = value.lower()

        return value


class ComplaintSubCategory(Base):
    __tablename__ = "complaint_subcategories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category_id = Column(Integer, ForeignKey("complaint_categories.id"))

    category = relationship("ComplaintCategory", back_populates="subcategories")
    complaints = relationship("Complaint", back_populates="subcategory")


class ComplaintStatus(str, enum.Enum):
    PENDING = "PENDING"  # Reçue, non traitée
    RECEIVED = "RECEIVED"  # En cours d'analyse
    IN_PROGRESS = "IN_PROGRESS"  # En cours de résolution
    RESOLVED = "RESOLVED"  # Résolue
    REJECTED = "REJECTED"  # Rejetée/Invalide


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    reference = Column(String, unique=True, index=True)  # ex: CP-2024-001
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)

    # Statut et Priorité
    status = Column(Enum(ComplaintStatus), default=ComplaintStatus.PENDING)
    priority = Column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH, URGENT

    # Liaisons Utilisateur & Géo
    citizen_id = Column(String, ForeignKey("users.id"))
    # Où ? (Pointe vers le niveau le plus bas de l'arbre Location choisi par l'user)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    # Quoi ? (Classification)
    subcategory_id = Column(Integer, ForeignKey("complaint_subcategories.id"), nullable=False)

    # Qui traite ? (Assignation automatique ou manuelle)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)

    # Dates
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relations
    citizen = relationship("User", foreign_keys=[citizen_id])
    location = relationship("Location", back_populates="complaints")
    subcategory = relationship("ComplaintSubCategory")
    organization = relationship("Organization")

    # Pour le futur : Photos/Pièces jointes
    # attachments = relationship("ComplaintAttachment", back_populates="complaint")

