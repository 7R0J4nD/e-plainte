from typing import Optional, List, Literal, Union
from datetime import datetime, timedelta

from pydantic_extra_types.phone_numbers import PhoneNumber
from pydantic import BaseModel, Field, EmailStr, field_validator, ValidationInfo

from .models import ComplaintStatus, ComplainantType, CanalType, FormatType, ComplainantSex, ComplainantAge





"""
        --- COMPLAINTS CATEGORIES SCHEMAS ---
"""
class ComplaintCategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    score: int


class ComplaintCategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    score: int


class ComplaintCategoryOutSimple(BaseModel):
    name: str

class ComplaintCategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    score: int



"""
        --- COMPLAINTS FOLLOW UP SCHEMAS ---
"""
class FollowUpUpdate(BaseModel):
    id: int
    description: Optional[str] = None
    opening_date: Optional[datetime] = None
    is_additional_info_required: Optional[bool] = None
    additional_info_request_date: Optional[datetime] = None
    additional_info_reception_date: Optional[datetime] = None
    conciliation_session_date: Optional[datetime] = None
    session_location: Optional[str] = None
    session_result: Optional[str] = None
    is_higher_assignment_required: Optional[bool] = None
    higher_conciliation_session_date: Optional[datetime] = None
    higher_session_location: Optional[str] = None
    higher_session_result: Optional[str] = None
    synthesis_result: Optional[str] = None
    is_complainant_satisfied: Optional[bool] = None
    closing_date: Optional[datetime] = None
    resolution_time: Optional[timedelta] = None
    final_observation: Optional[str] = None

    class Config:
        from_attributes = True



"""
        --- COMPLAINTS SCHEMAS ---
"""
class ComplaintBase(BaseModel):
    complaint_reason: str
    description: str
    location_id: int
    category_id: int
    canal: CanalType
    complainant_type: ComplainantType
    format: FormatType


# Schéma pour Plainte Anonyme
class ComplaintAnonymousCreate(ComplaintBase):
    is_anonymous: Literal[True] = Field(True) # Toujours True ici
    # On peut quand même laisser optionnel le téléphone pour le suivi
    #phone: Optional[str] = None


# Schéma pour Utilisateur Connecté
class ComplaintCreate(ComplaintBase):
    is_anonymous: bool = False
    complainant_first_name: str
    complainant_last_name: str
    complainant_email: EmailStr
    country_code: str
    complainant_phone_number: PhoneNumber
    complainant_sex: ComplainantSex
    complainant_age: ComplainantAge

    @field_validator("complainant_phone_number", mode="before")
    @classmethod
    def assemble_phone(cls, v: str, info: ValidationInfo):
        # On récupère le code pays envoyé
        code = info.data.get("country_code", "")
        # On fusionne pour l'envoyer au modèle SQLAlchemy
        full_path = f"{code}{v}".replace(" ", "").replace("-", "")
        return full_path

    @field_validator('category_id', 'location_id')
    @classmethod
    def validate_ids(cls, v: int, info):
        """Vérifie que les IDs sont strictement supérieurs à 0."""
        if v <= 0:
            raise ValueError(f"{info.field_name} must be a positive integer greater than 0")
        return v


ComplaintInput = Union[ComplaintCreate, ComplaintAnonymousCreate]


class ComplaintOut(BaseModel):
    id: int
    reference: str
    complaint_reason: str
    status: ComplaintStatus
    description: str
    complainant_first_name: Optional[str] = None
    complainant_last_name: Optional[str] = None
    complainant_email: Optional[EmailStr] = None
    complainant_phone_number: Optional[PhoneNumber] = None
    complainant_sex: Optional[str] = None
    complainant_age: Optional[str] = None
    complainant_type: str
    is_anonymous: bool
    canal: str
    format: str
    status: str
    follow_up: Optional[FollowUpUpdate] = None
    #priority: str
    created_at: datetime

    class Config:
        from_attributes = True



"""
        --- COMPLAINTS ATTACHMENT SCHEMAS ---
"""
class AttachmentOut(BaseModel):
    id: int
    file_name: str
    file_path: str
    class Config:
        from_attributes = True

class ComplaintDetailOut(ComplaintOut):
    description: str
    attachments: List[AttachmentOut] = []





class TimelineCreate(BaseModel):
    content: str
    is_internal: bool = False
    new_status: Optional[str] = None # Si on veut changer le statut en même temps

class TimelineOut(BaseModel):
    id: int
    event_type: str
    content: str
    old_status: Optional[str]
    new_status: Optional[str]
    is_internal: bool
    created_at: datetime
    author_name: str # On pourra mapper le nom de l'auteur ici

    class Config:
        from_attributes = True

