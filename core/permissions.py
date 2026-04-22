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
    STAFF_MANAGE = Resource.STAFF+":"+Action.MANAGE

    # Role permissions - Correction : ajout des permissions manquantes
    ROLE_CREATE = "role:create"
    ROLE_READ = "role:read"
    ROLE_UPDATE = "role:update"
    ROLE_DELETE = "role:delete"
    ROLE_MANAGE = "role:manage"  # ← Ajout de cette permission

    # Permission management (admin only)
    PERMISSION_CREATE = "permission:create"
    PERMISSION_READ = "permission:read"
    PERMISSION_UPDATE = "permission:update"
    PERMISSION_DELETE = "permission:delete"
    PERMISSION_MANAGE = "permission:manage"


# Rôles prédéfinis avec leurs permissions
ROLE_PERMISSIONS = {
    "ADMIN": [
        Permissions.USER_MANAGE,
        Permissions.STAFF_CREATE,
        Permissions.STAFF_READ,
        Permissions.STAFF_UPDATE,
        Permissions.STAFF_DELETE,
        Permissions.ROLE_MANAGE,
        Permissions.PERMISSION_MANAGE,
    ],
    "STAFF_MANAGER": [
        Permissions.USER_READ,
        Permissions.STAFF_CREATE,
        Permissions.STAFF_READ,
        Permissions.STAFF_UPDATE,
    ],
    "USER": [
        Permissions.USER_READ,
        Permissions.USER_UPDATE,  # propre profil uniquement
    ],
}



ROLE_PERMISSIONS_ = [
    {
        "role_code": "ADMIN",
        "label": "Administrator",
        "permissions": [
            Permissions.USER_MANAGE,
            Permissions.STAFF_MANAGE,
            Permissions.ROLE_MANAGE,
            Permissions.PERMISSION_MANAGE,
        ],
        "description": "Full system acces with this role.",
    },

    {
        "role_code": "STAFF_MANAGER",
        "label": "Staff manager",
        "permissions": [
            Permissions.USER_READ,
            Permissions.STAFF_CREATE,
            Permissions.STAFF_READ,
            Permissions.STAFF_UPDATE,
            Permissions.STAFF_MANAGE
        ],
        "description": "Can manage staff, complaint and follow up on complaint.",
    },

    {
        "role_code": "USER",
        "label": "End user",
        "permissions": [
            Permissions.USER_READ,
            Permissions.USER_UPDATE,  # propre profil uniquement
        ],
        "description": "User without any permissions except your own profil read an update.",
    },

]