import uuid
import enum
from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean, Enum, func, Integer
from sqlalchemy.orm import relationship
from core.database import Base
import datetime

from passlib.context import CryptContext


# Configuration du hachage des mots de passe
# todo: revoir l'option de hashage avec le secret key ou un autre secret reservé pour du hash
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")




class Role(Base):
    __tablename__ = "roles"

    code = Column(String, primary_key=True, index=True)
    label = Column(String, nullable=False)
    description = Column(String, nullable=True)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    users = relationship("User", back_populates="role")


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

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime, nullable=True)

    role_code = Column(String, ForeignKey("roles.code"))
    role = relationship("Role", back_populates="users")

    staff_profile = relationship("Staff", back_populates="user", uselist=False, cascade="all, delete-orphan")

    """# Polymorphism setup
    user_type = Column(String(50))
    __mapper_args__ = {
        "polymorphic_identity": "user",
        "polymorphic_on": user_type,
    }"""

    def verify_password(self, plain_password: str) -> bool:
        """Vérifie si le mot de passe correspond au hash stocké."""
        return pwd_context.verify(plain_password, self.hashed_password)

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash un mot de passe avant de le stocker."""
        return pwd_context.hash(password)



class StaffStatus(enum.Enum):
    active = "Active"
    inactive = "Inactive"
    on_leave = "On leave"



class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    # On lie via l'ID de l'utilisateur
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)

    hiring_date = Column(DateTime, default=datetime.datetime.utcnow)
    leaving_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(Enum(StaffStatus), default=StaffStatus.active, nullable=False) # e.g., 'ACTIVE', 'ON_LEAVE'

    user = relationship("User", back_populates="staff_profile")