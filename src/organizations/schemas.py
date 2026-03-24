from pydantic import BaseModel
from typing import Optional

class OrganizationBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    region_id: Optional[int] = None
    prefecture_id: Optional[int] = None

class OrganizationCreate(OrganizationBase):
    pass

class OrganizationOut(OrganizationBase):
    id: int
    class Config:
        from_attributes = True