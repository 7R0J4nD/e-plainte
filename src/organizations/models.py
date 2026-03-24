from sqlalchemy import Column, String, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship
from core.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    code = Column(String, unique=True, index=True)  # ex: DR-MAR (Direction Régionale Maritime)
    description = Column(Text, nullable=True)

    # Localisation de l'organisation
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    prefecture_id = Column(Integer, ForeignKey("prefectures.id"), nullable=True)

    # Relations
    staff_members = relationship("Staff", back_populates="organization")
    region = relationship("Region")
    prefecture = relationship("Prefecture")

    