from datetime import datetime

from sqlalchemy.orm import Session

from pydantic import EmailStr
from fastapi import HTTPException

from .exceptions import UserAlreadyExistsException
from .models import User, Role
from .schemas import UserCreate, UserUpdateProfile
import uuid

class UserController:

    def __init__(self):
        """Initialize controller with services.

        Args:

        """
        return


    @staticmethod
    def get_user_by_identifier(db: Session, email: EmailStr = None, user_id: str = None) -> User | None:
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if user: return user
        if email:
            user = db.query(User).filter(User.email == email).first()
            if user: return user

        return None

    @staticmethod
    def get_all_users(db: Session, is_active: bool = None):
        query = db.query(User)
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        return query.all()

    """@staticmethod
    def get_user_by_email(db: Session, email: str):
        return db.query(User).filter(User.email == email).first()"""

    def create_user(self, db: Session, new_user: UserCreate):

        existing_user = self.get_user_by_identifier(db, email=new_user.email)

        if existing_user:
            raise UserAlreadyExistsException

        db_user = User(
            email=new_user.email,
            role_code="BASE",
            is_active=False,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def get_user(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def update_user(db: Session, user_id: str, profile_data: UserUpdateProfile):
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return None

        hashed_password = User.hash_password(profile_data.password)

        db_user.first_name = profile_data.first_name
        db_user.last_name = profile_data.last_name
        db_user.hashed_password = hashed_password
        db_user.is_profile_completed = True
        db_user.is_active = True  # L'utilisateur peut maintenant se connecter

        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def soft_delete_user(db: Session, user_id: str) -> bool:
        """Marque l'utilisateur comme supprimé sans effacer les données."""
        db_user = db.query(User).filter(User.id == user_id, User.deleted_at == None).first()
        if not db_user:
            return False

        db_user.is_active = False
        db_user.deleted_at = datetime.utcnow()

        db.commit()
        return True

    @staticmethod
    def hard_delete_user(db: Session, user_id: str) -> bool:
        """Supprime définitivement l'utilisateur de la base de données."""
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return False

        db.delete(db_user)
        db.commit()
        return True
