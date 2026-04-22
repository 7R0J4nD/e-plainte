
from sqlalchemy.orm import Session

from utilities.exceptions import RoleAlreadyExistsException, RoleNotFoundException, UserNotFoundException, InvalidPermissionCodeException

from core.models.permission import Role, Permission
from core.schemas.role import RolePermissionsUpdate

from src.users.controllers import UserController
from src.users.schemas import RoleCreate, RoleUpdate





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
        db_role = db.query(Role).filter(Role.code == code.upper()).first()
        if db_role:
            db.delete(db_role)
            db.commit()
            return True
        return False

    @staticmethod
    def update_users_role(db: Session, code: str, user_id: str):
        db_user = UserController.get_user_by_identifier(db, user_id=user_id)

        if not db_user:
            raise UserNotFoundException

        db_user.role_code = code
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def add_permissions_to_role(db: Session, role_code: str, permissions_in: RolePermissionsUpdate):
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

        """# 5. Retourner le résultat
        return {
            "message": f"Permissions attribuées au rôle '{role_code}' avec succès",
            "role_code": role_code,
            "permissions_assigned": len(permissions),
            "permissions": [p.code for p in permissions]
        }"""

        return role