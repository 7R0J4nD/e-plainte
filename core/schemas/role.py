from typing import Optional

from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator
from typing import List


class PermissionsOut(BaseModel):
    code: str
    resource: str
    action: str
    description: Optional[str] = None

    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RolePermissionsUpdate(BaseModel):
    permission_codes: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "permission_codes": ["user:read", "user:create", "staff:read"]
            }
        }




#
#   ROLES SCHEMAS
#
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
    permissions: list[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("permissions", mode="before")
    @classmethod
    def flatten_permissions(cls, v):
        # Si les données viennent de l'ORM (objets avec un attribut 'code')
        if isinstance(v, list) and len(v) > 0 and not isinstance(v[0], str):
            return [p.code for p in v]
        # Si c'est déjà des dictionnaires (cas JSON brut)
        if isinstance(v, list) and len(v) > 0 and isinstance(v[0], dict):
            return [p.get("code") for p in v]
        return v


class UserRoleOut(RoleBase):
    pass


class UserRoleUpdate(BaseModel):
    role: str

