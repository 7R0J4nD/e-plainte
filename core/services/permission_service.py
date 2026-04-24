
from typing import List, Dict

from sqlalchemy.orm import Session

from core.models.permission import Permission, Role, role_permission
from core.permissions import ROLE_PERMISSIONS, Permissions

from src.users.models import User


class PermissionService:

    @staticmethod
    def init_default_permissions(db: Session):
        """Initialise les permissions et rôles par défaut"""
        # Créer les permissions
        for attr_name in dir(Permissions):
            if not attr_name.startswith('_'):
                permission_code = getattr(Permissions, attr_name)
                if isinstance(permission_code, str) and ':' in permission_code:
                    resource, action = permission_code.split(':')
                    perm = db.query(Permission).filter(Permission.code == permission_code).first()
                    if not perm:
                        perm = Permission(
                            code=permission_code,
                            resource=resource,
                            action=action
                        )
                        db.add(perm)

        db.commit()

        """# Créer les rôles et assigner les permissions
        for role_code, permissions_list in ROLE_PERMISSIONS.items():
            role = db.query(Role).filter(Role.code == role_code).first()
            if not role:
                role = Role(code=role_code, label=role_code.capitalize())
                db.add(role)
                db.flush()

            # Assigner les permissions
            for perm_code in permissions_list:
                perm = db.query(Permission).filter(Permission.code == perm_code).first()
                if perm and perm not in role.permissions:
                    role.permissions.append(perm)"""

        # Créer les rôles et assigner les permissions
        for data_role_permission in ROLE_PERMISSIONS:
            role = db.query(Role).filter(Role.code == data_role_permission.get("role_code")).first()
            if not role:
                role = Role(
                    code=data_role_permission.get("role_code"),
                    label=data_role_permission.get("label"),
                    description=data_role_permission.get("description")
                )
                db.add(role)
                db.flush()

            # Assigner les permissions
            for perm_code in data_role_permission.get("permissions"):
                perm = db.query(Permission).filter(Permission.code == perm_code).first()
                if perm and perm not in role.permissions:
                    role.permissions.append(perm)

        db.commit()

    @staticmethod
    def get_permissions(db: Session) -> List[Permission]:
        permissions = db.query(Permission).all()
        return permissions

    @staticmethod
    def get_user_permissions(user_id: str, db: Session) -> List[str]:
        """Récupère les permissions d'un utilisateur avec cache"""
        # TODO: Ajouter cache Redis
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.role:
            return []

        return [p.code for p in user.role.permissions]

    @staticmethod
    def check_permission(user_id: str, required_permission: str, db: Session) -> bool:
        """Vérifie si un utilisateur a une permission spécifique"""
        user_permissions = PermissionService.get_user_permissions(user_id, db)
        return required_permission in user_permissions