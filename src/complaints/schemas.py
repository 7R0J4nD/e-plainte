from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from .models import ComplaintStatus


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
