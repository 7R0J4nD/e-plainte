from pydantic import BaseModel, EmailStr, ConfigDict, Field
from typing import Optional
from datetime import datetime
from .models import StaffStatus






class UserOutForStaff(BaseModel):
    id: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    is_profile_completed: bool
    role_code: str
    staff_profile: Optional[StaffProfileOut] = None  # None if user isn't Staff member
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


#
#   STAFF SCHEMAS
#
class PromoteToStaff(BaseModel):
    organization_id: int
    status: StaffStatus
    hiring_date: Optional[datetime] = None

class StaffProfileOut(BaseModel):
    id: int
    hiring_date: datetime
    leaving_date: datetime
    status: StaffStatus
    organization_id: int
    user: UserOutForStaff

    class Config:
        from_attributes = True

#
#   USER SCHEMAS
#
class UserBase(BaseModel):
    firstname: str | None
    last_name: str | None
    email: EmailStr
    role_code: str


class UserCreate(BaseModel):
    email: EmailStr


class UserUpdateProfile(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=30)
    last_name: str = Field(..., min_length=2, max_length=30)
    password: str = Field(..., min_length=8)


class UserOut(BaseModel):
    id: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    is_profile_completed: bool
    role_code: str
    staff_profile: Optional[StaffProfileOut] = None  # None if user isn't Staff member
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)





