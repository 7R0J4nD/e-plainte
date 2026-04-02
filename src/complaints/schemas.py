from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from .models import ComplaintStatus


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


class ComplaintCreate(BaseModel):
    title: str
    description: str
    district_id: int
    subcategory_id: int
    priority: Optional[str] = "MEDIUM"


class ComplaintOut(BaseModel):
    id: int
    reference: str
    title: str
    status: ComplaintStatus
    priority: str
    created_at: datetime

    class Config:
        from_attributes = True
