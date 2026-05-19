from pydantic import BaseModel, Field, model_validator
from typing import Optional, List




"""
class LocationBase(BaseModel):

    name: str = Field(..., min_length=1, max_length=255)
    level: int = Field(..., ge=1, le=15)  # Niveau entre 1 et 10
    code: Optional[str] = Field(None, max_length=50)
    parent_id: Optional[int] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)

    @model_validator(mode='after')
    def validate_location(self) -> 'LocationBase':
        if self.level == 1:
            # Niveau 1 : code obligatoire, pas de parent
            if not self.code:
                raise ValueError('Code is mandatory for level 1 locations')
            if self.parent_id is not None:
                raise ValueError('Level 1 locations cannot have a parent')
        elif self.level > 1:
            # Niveau > 1 : parent obligatoire
            if self.parent_id is None:
                raise ValueError(f"Parent ID is required for level {self.level} locations")

        return self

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
    #Pour retourner une branche complète (ex: une ville et ses quartiers).
    sub_locations: List["LocationTreeOut"] = []
    
"""


from pydantic import BaseModel, Field, field_validator, ValidationInfo
from typing import Optional, List, Dict, Any
from datetime import datetime



class LocationTypeBaseSimple(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="Slug unique: 'region', 'prefecture'")

# ============ LocationType Schemas ============
class LocationTypeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="Slug unique: 'region', 'prefecture'")
    name_fr: Optional[str] = Field(None, max_length=100)
    level: int = Field(..., ge=1, le=10, description="Niveau hiérarchique (1 pour le plus haut)")
    code_prefix: Optional[str] = Field(None, max_length=4, description="Préfixe pour les codes: 'RG', 'PF'")
    description: Optional[str] = None
    is_active: bool = True
    # display_order: Optional[int] = None


class LocationTypeCreate(LocationTypeBase):
    pass


class LocationTypeUpdate(BaseModel):
    name: Optional[str] = None
    name_fr: Optional[str] = None
    description: Optional[str] = None
    code_prefix: Optional[str] = None
    is_active: Optional[bool] = None
    #display_order: Optional[int] = None
    #metadata: Optional[Dict[str, Any]] = None


class LocationTypeOut(LocationTypeBase):
    id: int
    locations_count: Optional[int] = None

    class Config:
        from_attributes = True


# ============ Location Schemas ============
class LocationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    type_id: int = Field(..., description="ID du type de localisation")
    code: Optional[str] = Field(None, max_length=50)
    parent_id: Optional[int] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)


class LocationCreate(LocationBase):
    pass


class LocationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    code: Optional[str] = Field(None, max_length=50)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)



class LocationOut(LocationBase):
    id: int
    location_type: Optional[LocationTypeOut] = None
    parent: Optional['LocationOut'] = None

    class Config:
        from_attributes = True


class LocationTreeOut(BaseModel):
    """Représentation arborescente d'une location avec ses enfants"""
    id: int
    name: str
    code: Optional[str] = None
    location_type: LocationTypeOut
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    children: List['LocationTreeOut'] = []

    class Config:
        from_attributes = True


# Mise à jour des références forward
LocationOut.model_rebuild()
LocationTreeOut.model_rebuild()