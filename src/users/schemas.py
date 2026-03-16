from pydantic import BaseModel, EmailStr, ConfigDict, Field
from typing import Optional
from datetime import datetime


class RoleBase(BaseModel):
    code: str
    label: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    label: Optional[str] = None
    description: Optional[str] = None


class RoleOut(RoleBase):
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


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

class UserRoleUpdate(BaseModel):
    role: str


class UserOut(BaseModel):
    id: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    is_profile_completed: bool
    created_at: datetime
    updated_at: datetime  # Nouveau champ

    model_config = ConfigDict(from_attributes=True)


class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerify(BaseModel):
    email: EmailStr
    code: str


class StaffOut(UserOut):
    hiring_date: datetime
    status: str

