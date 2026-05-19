from datetime import timedelta

from pydantic import BaseModel, field_validator
from typing import Optional

from src.locations.schemas import LocationTypeBaseSimple
from src.complaints.schemas import ComplaintCategoryOutSimple



class OrganizationBaseSimple(BaseModel):
    name: str
    code: str

class OrganizationBase(BaseModel):
    name: str
    code: str
    location_id: int
    resolution_time: timedelta
    description: Optional[str] = None
    parent_id: Optional[int] = None


class OrganizationCreate(OrganizationBase):
    pass

    from pydantic import field_validator

    @field_validator('location_id', 'parent_id')
    @classmethod
    def validate_ids(cls, v, info):
        # On autorise None uniquement pour parent_id
        if v is None:
            if info.field_name == 'location_id':
                raise ValueError("location_id is required and cannot be null")
            return v

        # Vérification du nombre positif
        if v <= 0:
            msg = "must be greater than 0"
            if info.field_name == 'parent_id':
                msg += " or null"
            raise ValueError(f"{info.field_name} {msg}")

        return v


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    resolution_time: Optional[timedelta] = None
    description: Optional[str] = None
    location_id: Optional[int] = None


class OrganizationOut(OrganizationBase):
    id: int

    resolution_time: Optional[timedelta] = None

    # Optionnel : pour voir les sous-entités dans l'API
    # sub_organizations: List["OrganizationOut"] = []

    class Config:
        from_attributes = True




class OrganizationCompetenceBase(BaseModel):
    organization_id: int
    category_id: int
    label: Optional[str] = None
    location_id: Optional[int] = None # Si None = Compétence Nationale

class OrganizationCompetenceCreate(OrganizationCompetenceBase):
    pass

class OrganizationCompetenceOut(OrganizationCompetenceBase):
    id: int
    # Changement des noms pour matcher les relations du modèle
    organization: OrganizationBaseSimple
    category: ComplaintCategoryOutSimple
    location: Optional[LocationTypeBaseSimple] = None # Optional car nullable dans le modèle
    label: Optional[str] = None

    class Config:
        from_attributes = True
