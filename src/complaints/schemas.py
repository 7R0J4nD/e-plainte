from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime

from .models import ComplaintStatus, ComplainantType, CanalType, FormatType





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


class ComplaintCategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    score: int



"""
        --- COMPLAINTS FOLLOW UP SCHEMAS ---
"""
class FollowUpUpdate(BaseModel):
    date_demande_info: Optional[datetime] = None
    info_complementaire_requise: Optional[str] = None
    date_seance_conciliation: Optional[datetime] = None
    lieu_seance: Optional[str] = None
    pv_seance: Optional[str] = None
    resolution_trouvee: Optional[str] = None
    assignation_niveau_superieur: Optional[str] = None
    synthese_resolution: Optional[str] = None
    satisfaction_plaignant: Optional[str] = None
    date_cloture: Optional[datetime] = None



"""
        --- COMPLAINTS SCHEMAS ---
"""
class ComplaintBase(BaseModel):
    title: str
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
class ComplaintAuthCreate(ComplaintBase):
    is_anonymous: bool = False


class ComplaintOut(BaseModel):
    id: int
    reference: str
    title: str
    status: ComplaintStatus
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

