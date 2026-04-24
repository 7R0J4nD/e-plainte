from typing import Optional

from datetime import datetime

from pydantic import BaseModel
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