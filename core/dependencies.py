import logging

from typing import List

from fastapi import Depends, HTTPException, status
from jose import jwt, JWTError

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.config import settings
from core.database import get_db
from core.models.permission import Permission

from src.auth.controllers import AuthController
from src.users.models import User, Role


# core/dependencies.py
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials



AuthCtrl = AuthController()

def require_role(required_roles: list[Role]):
    def role_checker(current_user: User = Depends(AuthCtrl.get_current_user)):
        if current_user.role_code not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return current_user
    return role_checker


logger = logging.getLogger(__name__)

security = HTTPBearer()


async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db)
) -> User:
    """Récupère l'utilisateur courant à partir du token JWT"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        token_version: int = payload.get("token_version", 0)

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )

        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        # Vérifier la version du token (invalidation)
        if user.token_version != token_version:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token revoked"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )

        return user

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


def get_user(user_id: str, db: Session) -> User:
    return db.query(User).filter(User.id == user_id).first()



def check_users_existence(db: Session, users_id: list[str]):
    if not users_id:
        return []

    return  db.execute(select(User).where(User.id.in_(users_id))).scalars().first()


def get_user_permissions(user: User, db: Session) -> List[str]:
    """Récupère toutes les permissions d'un utilisateur"""
    if not user.role:
        return []

    return [p.code for p in user.role.permissions]


def require_permissions_old(required_permissions: List[str]):
    """
    Décorateur pour vérifier les permissions requises

    Usage:
        @require_permissions([Permissions.USER_CREATE, Permissions.USER_MANAGE])
        async def create_user(...):
            ...
    """

    async def permission_dependency(
            current_user: User = Depends(get_current_user),
            db: Session = Depends(get_db)
    ):
        # Récupérer les permissions de l'utilisateur
        user_permissions = get_user_permissions(current_user, db)

        # Vérifier si l'utilisateur a toutes les permissions requises
        # Sinon s'il a une permission globale
        missing_permissions = [p for p in required_permissions if p not in user_permissions and f"{p.split(':')[0]}:manage" not in user_permissions]

        logger.info(f"MISSING PERMISSION: {missing_permissions}")

        if missing_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permissions: {', '.join(missing_permissions)}"
            )

        return current_user

    return permission_dependency


def require_permissions(required_permissions: List[str]):
    """
    Décorateur pour vérifier les permissions requises

    Usage:
        @require_permissions([Permissions.USER_CREATE, Permissions.USER_MANAGE])
        async def create_user(...):
            ...
    """

    async def permission_dependency(
            current_user: User = Depends(get_current_user),
            db: Session = Depends(get_db)
    ):
        # Récupérer les permissions de l'utilisateur
        user_permissions = get_user_permissions(current_user, db)

        # Vérifier si l'utilisateur a une permission "manage" pour chaque ressource requise
        # Si oui, on considère qu'il a toutes les permissions pour cette ressource
        managed_resources = set()
        for perm in user_permissions:
            if perm.endswith(":manage"):
                resource = perm.split(":")[0]
                managed_resources.add(resource)

        # Vérifier les permissions manquantes
        missing_permissions = []
        for required in required_permissions:
            # Si l'utilisateur a la permission exacte, c'est bon
            if required in user_permissions:
                continue

            # Si l'utilisateur a la permission manage pour cette ressource, c'est bon aussi
            resource = required.split(":")[0]
            if resource in managed_resources:
                continue

            # Sinon, c'est une permission manquante
            missing_permissions.append(required)

        logger.info(f"MISSING PERMISSION: {missing_permissions}")

        if missing_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permissions: {', '.join(missing_permissions)}"
            )

        return current_user

    return permission_dependency


# Version simplifiée pour une seule permission
def require_permission(permission: str):
    """Vérifie une seule permission"""
    return require_permissions([permission])