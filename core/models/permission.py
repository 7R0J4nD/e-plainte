# models/permission.py
from sqlalchemy import Column, String, DateTime, ForeignKey, Table
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

# Table d'association Role-Permission
"""
                ROLES AND PERMISSIONS MODELS
"""
# Table d'association Role-Permission
role_permission = Table(
    "role_permission",
    Base.metadata,
    Column("role_code", String, ForeignKey("roles.code"), primary_key=True),
    Column("permission_code", String, ForeignKey("permissions.code"), primary_key=True),
)


class Permission(Base):
    __tablename__ = "permissions"

    code = Column(String, primary_key=True, index=True)  # ex: "user:create", "post:delete"
    resource = Column(String, nullable=False)  # ex: "user", "post", "staff"
    action = Column(String, nullable=False)  # ex: "create", "read", "update", "delete"
    description = Column(String, nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    # Relations
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")



class Role(Base):
    __tablename__ = "roles"

    code = Column(String, primary_key=True, index=True)
    label = Column(String, nullable=False)
    description = Column(String, nullable=True)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    users = relationship("User", back_populates="role")

    permissions = relationship("Permission", secondary=role_permission, back_populates="roles")