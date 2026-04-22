from pydantic import BaseModel
from typing import List





class RolePermissionsUpdate(BaseModel):
    permission_codes: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "permission_codes": ["user:read", "user:create", "staff:read"]
            }
        }