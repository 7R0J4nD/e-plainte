from datetime import datetime, date

from sqlalchemy.orm import Session

from pydantic import EmailStr

from core.exceptions import UserAlreadyExistsException, UnprocessableActionException, RessourceNotFoundException

from core.models.permission import Role

from src.users.models import User, Staff
from src.users.schemas import UserCreate, UserUpdateProfile, PromoteToStaff, PasswordChangeRequest, UserUpdateRequest






class StaffController:
    def __init__(self):
        return

    @staticmethod
    def list_staff(
            db: Session, status: str = None, start_date: date = None, end_date: date = None, skip: int = 0,
            limit: int = 100
    ):
        query = db.query(Staff)

        # Filtrage par statut
        if status:
            query = query.filter(Staff.status == status)

        # Filtrage par plage de dates (ex : date de création)
        if start_date:
            query = query.filter(Staff.created_at >= start_date)
        if end_date:
            query = query.filter(Staff.created_at <= end_date)

        # Pagination
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def promote_to_staff(db: Session, user_id: str, data: PromoteToStaff):
        """Transforme un utilisateur existant en personnel."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None

        if user.is_system_user:
            raise UnprocessableActionException("Not authorized ! System users can't be promote to staff.")

        # Si le profil staff n'existe pas, on le crée
        if not user.staff_profile:
            new_staff = Staff(
                user_id=user.id,
                status=data.status,
                organization_id=data.organization_id,
                hiring_date=data.hiring_date or datetime.now()
            )
            db.add(new_staff)
            user.role_code = "STAFF"

        else:
            # S'il existait déjà (ex : ancien employé), on le réactive
            user.staff_profile.status = "ACTIVE"
            user.staff_profile.hiring_date = data.hiring_date or datetime.now()

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def demote_from_staff(db: Session, user_id: str):
        """Retire le statut de personnel (devient simple utilisateur)."""
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return None

        if user.is_system_user:
            raise UnprocessableActionException("Not authorized ! System users can't be demote to staff.")

        if user and user.staff_profile:
            # Option A : On supprime le profil (Hard demote)
            # db.delete(user.staff_profile)
            # Option B : On le met juste en 'INACTIVE' (Soft demote)
            user.staff_profile.status = "INACTIVE"
            user.staff_profile.leaving_date = datetime.now()

            user.role_code = "USER"  # On remet le rôle de base
            db.commit()
            db.refresh(user)
        return user








class UserController:

    def __init__(self):
        """Initialize controller with services."""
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
    def get_all_users(db: Session, is_active: bool = None, is_system_user: bool = None) -> list[User]:
        query = db.query(User)

        if is_system_user:
            query = query.filter(User.is_system_user == True)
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
            role_code="USER",
            is_active=True,
            is_profile_completed=False

        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def get_user(db: Session, user_id: int) -> User | None:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def update_user_profile(db: Session, user_id: str, profile_data: UserUpdateProfile):
        """
        Permet à l'utilisateur de complèter son profile et de definir un mot de passe juste après son inscription par
        email.
        Args:
            db: Session
            user_id: str
            profile_data: UserUpdateProfile

        Returns:
            user: User

        """
        q = db.query(User)
        db_user = q.filter(User.id == user_id, User.is_profile_completed == False, User.is_system_user==False).first()

        if not db_user:
            return None

        hashed_password = User.hash_password(profile_data.password)

        db_user.first_name = profile_data.first_name.title()
        db_user.last_name = profile_data.last_name.upper()
        db_user.hashed_password = hashed_password
        db_user.is_profile_completed = True
        db_user.is_active = True  # L'utilisateur peut maintenant se connecter

        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def update_user(db: Session, current_user: User, profile_data: UserUpdateRequest):
        """
        Permet à l'utilisateur de mèttre à jour ses infos.

        Args:
            db: Session
            current_user: User
            profile_data: UserUpdateRequest

        Returns:
            user: User

        """
        db_user = db.query(User).filter(User.id == current_user.id).first()
        if not db_user:
            raise RessourceNotFoundException
        # Mise à jour dynamique des champs fournis

        if profile_data.first_name is not None:
            db_user.first_name = profile_data.first_name.title()

        if profile_data.last_name is not None:
            db_user.last_name = profile_data.last_name.upper()

        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def change_password(db: Session, current_user: User, password_data: PasswordChangeRequest):
        # 1. Récupérer l'utilisateur en base
        db_user = db.query(User).filter(User.id == current_user.id).first()
        if not db_user:
            raise RessourceNotFoundException

        # 2. Vérifier si l'ancien mot de passe est correct
        if not User().verify_password(password_data.old_password):
            raise UnprocessableActionException("Incorrect old password !")

        # 3. Hacher et mettre à jour le nouveau mot de passe
        db_user.hashed_password = User.hash_password(password_data.new_password)

        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def soft_delete_user(db: Session, user_id: str) -> bool:
        """Marque l'utilisateur comme supprimé sans effacer les données."""
        db_user = db.query(User).filter(User.id == user_id, User.deleted_at is None).first()
        if not db_user:
            return False

        db_user.is_active = False
        db_user.deleted_at = datetime.now()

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

    @staticmethod
    def reset_password(db: Session, email: str, new_password: str):
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return False

        new_hashed_password = User.hash_password(new_password)
        user.hashed_password = new_hashed_password
        user.updated_at = datetime.now()
        db.commit()
        return True



    """def retrieve_user_role(self, db: Session, user_id: str):
        db_user = self.get_user_by_identifier(db, user_id=user_id)

        if not db_user:
            raise UserNotFoundException

        return db.query(Role).filter(Role.code == db_user.role_code).first()"""


