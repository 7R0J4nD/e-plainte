# core/permissions.py
from enum import Enum


class Resource(str, Enum):
    USER = "user"
    STAFF = "staff"
    ROLE = "role"
    PERMISSION = "permission"


class Action(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    MANAGE = "manage"  # Toutes les actions


# Format: "{resource}:{action}"
class Permissions:
    # User permissions
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_MANAGE = "user:manage"



    # Staff permissions
    STAFF_CREATE = "staff:create"
    STAFF_READ = "staff:read"
    STAFF_UPDATE = "staff:update"
    STAFF_DELETE = "staff:delete"

    # Role permissions
    ROLE_CREATE = "role:create"
    ROLE_READ = "role:read"
    ROLE_UPDATE = "role:update"
    ROLE_DELETE = "role:delete"

    # Permission management (admin only)
    PERMISSION_MANAGE = "permission:manage"


# Rôles prédéfinis avec leurs permissions
ROLE_PERMISSIONS = {
    "admin": [
        Permissions.USER_MANAGE,
        Permissions.STAFF_CREATE,
        Permissions.STAFF_READ,
        Permissions.STAFF_UPDATE,
        Permissions.STAFF_DELETE,
        Permissions.ROLE_MANAGE,
        Permissions.PERMISSION_MANAGE,
    ],
    "staff_manager": [
        Permissions.USER_READ,
        Permissions.STAFF_CREATE,
        Permissions.STAFF_READ,
        Permissions.STAFF_UPDATE,
    ],
    "user": [
        Permissions.USER_READ,
        Permissions.USER_UPDATE,  # propre profil uniquement
    ],
}