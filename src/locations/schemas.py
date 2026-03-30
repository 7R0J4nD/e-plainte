from pydantic import BaseModel, field_validator, ValidationInfo
from typing import Optional, List





class LocationBase(BaseModel):
    name: str
    level: int
    code: Optional[str] = None
    parent_id: Optional[int] = None
    neighborhood: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @field_validator('code')
    @classmethod
    def code_required_for_level_1(cls, v, info):
        if info.data.get('level') == 1 and not v:
            raise ValueError('Code is mandatory for level 1 locations')
        return v

    @field_validator('parent_id')
    @classmethod
    def check_parent_requirement(cls, v: Optional[int], info: ValidationInfo):
        """
        Vérifie qu'un parent est spécifié pour tout niveau > 1.
        """
        level = info.data.get('level')
        if level and level > 1 and v is None:
            raise ValueError(f"Un parent_id est requis pour une localisation de niveau {level}.")
        return v

    class Config:
        from_attributes = True


class LocationCreate(LocationBase):
    pass


class LocationOut(LocationBase):
    id: int


class LocationUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    neighborhood: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class LocationTreeOut(LocationOut):
    """Pour retourner une branche complète (ex: une ville et ses quartiers)."""
    sub_locations: List["LocationTreeOut"] = []