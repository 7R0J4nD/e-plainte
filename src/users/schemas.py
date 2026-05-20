
import re

from pydantic import BaseModel, EmailStr, ConfigDict, Field, field_validator
from typing import Optional
from datetime import datetime
from .models import StaffStatus






class UserOutForStaff(BaseModel):
    id: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    role_code: str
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
    leaving_date: Optional[datetime] = None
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
    first_name: str = Field(..., min_length=3, max_length=30)
    last_name: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        # Vérifie la présence d'une majuscule
        if not re.search(r"[A-Z]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins une majuscule."
            )

        # Vérifie la présence d'un chiffre
        if not re.search(r"[0-8]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins un chiffre."
            )

        # Vérifie la présence d'un caractère spécial
        if not re.search(r"[ !@#$%^&*(),.?\":{}|<>+-]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins un caractère spécial."
            )

        return v


class UserUpdateRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    old_password: str = Field(..., description="Le mot de passe actuel de l'utilisateur")
    new_password: str = Field(..., min_length=8, description="Le nouveau mot de passe (min 8 caractères)")

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        # Vérifie la présence d'une majuscule
        if not re.search(r"[A-Z]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins une majuscule."
            )

        # Vérifie la présence d'un chiffre
        if not re.search(r"[0-8]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins un chiffre."
            )

        # Vérifie la présence d'un caractère spécial
        if not re.search(r"[ !@#$%^&*(),.?\":{}|<>+-]", v):
            raise ValueError(
                "Le mot de passe doit contenir au moins un caractère spécial."
            )

        return v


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





