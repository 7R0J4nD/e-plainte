
from sqlalchemy.orm import Session

from core.exceptions import (
    RoleAlreadyExistsException, RoleNotFoundException, UserNotFoundException, InvalidPermissionCodeException,
    UnprocessableActionException
)

from core.models.permission import Role, Permission
from core.schemas.role import RolePermissionsUpdate, RoleCreate, RoleUpdate

from src.users.controllers import UserController






class RoleController:

    def __init__(self):
        return


    @staticmethod
    def get_roles(db: Session):
        return db.query(Role).all()

    @staticmethod
    def get_role_by_code(db: Session, code: str):
        return db.query(Role).filter(Role.code == code.upper()).first()

    def create_role(self, db: Session, new_role: RoleCreate):
        if self.get_role_by_code(db, new_role.code):
            raise RoleAlreadyExistsException

        db_role = Role(
            code=new_role.code.upper(),
            label=new_role.label,
            description=new_role.description
        )
        db.add(db_role)
        db.commit()
        db.refresh(db_role)
        return db_role

    @staticmethod
    def update_role(db: Session, code: str, role_in: RoleUpdate):
        if code == "ADMIN" or code == "USER":
            raise UnprocessableActionException("Access denied xxx !!! Missing authorization to update this role.")

        db_role = db.query(Role).filter(Role.code == code.upper()).first()
        if not db_role:
            raise RoleNotFoundException

        update_data = role_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_role, key, value)

        db.commit()
        db.refresh(db_role)
        return db_role

    @staticmethod
    def delete_role(db: Session, code: str):
        from src.users.models import User

        if code.upper() in ["ADMIN", "USER"]:
            raise UnprocessableActionException("Access denied xxx !!! Why do you want to delete this role ?")

        db_role = db.query(Role).filter(Role.code == code.upper()).first()

        if db_role:
            # Compte les utilisateurs actifs associés à ce rôle (exclut les soft-deleted)
            user_count = db.query(User).filter(
                User.role_code == db_role.code,
                User.deleted_at is None
            ).count()

            if user_count > 0:
                raise UnprocessableActionException(
                    f"Cannot delete role '{code}': it is currently assigned to {user_count} user(s)."
                )

            db.delete(db_role)
            db.commit()
            return True
        return False

    @staticmethod
    def update_users_role(db: Session, code: str, user_id: str):
        code = code.upper()
        if code == "ADMIN":
            raise UnprocessableActionException("Access denied xxx !!! Only SYSTEM ADMIN can have ADMIN role.")

        db_user = UserController.get_user_by_identifier(db, user_id=user_id)

        if not db_user:
            raise UserNotFoundException

        if db_user.is_system_user:
            raise UnprocessableActionException("Access denied xxx !!! Missing authorization to change this system user's role.")

        db_user.role_code = code
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def add_permissions_to_role(db: Session, role_code: str, permissions_in: RolePermissionsUpdate):

        if role_code == "ADMIN":
            raise UnprocessableActionException("Access denied xxx !!! This role has permissions that you don't have.")

        # 1. Vérifier que le rôle existe
        role = db.query(Role).filter(Role.code == role_code).first()
        if not role:
            raise RoleNotFoundException

        # 2. Vérifier que toutes les permissions existent
        permissions = db.query(Permission).filter(Permission.code.in_(permissions_in.permission_codes)).all()

        # Vérifier si des permissions sont invalides
        found_codes = {p.code for p in permissions}
        missing_codes = set(permissions_in.permission_codes) - found_codes

        if missing_codes:
            raise InvalidPermissionCodeException(f"Invalid permission code : {', '.join(missing_codes)}")

        # 3. Attribuer les permissions (remplacement complet)
        role.permissions = permissions

        db.commit()
        db.refresh(role)

        return role

    @staticmethod
    def get_role_permissions(db: Session, role_code: str):
        role = db.query(Role).filter(Role.code == role_code).first()
        if not role:
            raise RoleNotFoundException

        permissions = role.permissions
        return permissions
