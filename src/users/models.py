import uuid
import enum
from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean, Enum, func, Integer, Table
from sqlalchemy.orm import relationship
from core.database import Base

from passlib.context import CryptContext


# Configuration du hachage des mots de passe
# todo: revoir l'option de hashage avec le secret key ou un autre secret reservé pour du hash
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")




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


"""
                USER'S MODELS
"""
class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=True)
    token_version = Column(Integer, default=0)

    is_active = Column(Boolean, default=False)
    is_profile_completed = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    role_code = Column(String, ForeignKey("roles.code"))
    role = relationship("Role", back_populates="users")

    staff_profile = relationship("Staff", back_populates="user", uselist=False, cascade="all, delete-orphan")

    def verify_password(self, plain_password: str) -> bool:
        """Vérifie si le mot de passe correspond au hash stocké."""
        return pwd_context.verify(plain_password, self.hashed_password)

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash un mot de passe avant de le stocker."""
        return pwd_context.hash(password)


#
#   STAFF MODEL AND DEPENDENCY
#
class StaffStatus(enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    ON_LEAVE = "ON_LEAVE"


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    hiring_date = Column(DateTime(timezone=True), server_default=func.now())
    leaving_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(StaffStatus), default=StaffStatus.ACTIVE, nullable=False)  # e.g., 'ACTIVE', 'ON_LEAVE'

    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)

    user = relationship("User", back_populates="staff_profile")
    organization = relationship("Organization", back_populates="staff_members")
    location = relationship("Location")
