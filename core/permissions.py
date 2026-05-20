# core/permissions.py
from enum import Enum





class Role(str, Enum):
    ADMIN = "ADMIN"
    USER = "USER"
    STAFF = "STAFF"


class Resource(str, Enum):
    USER = "user"
    STAFF = "staff"
    ROLE = "role"
    PERMISSION = "permission"
    LOCATION_TYPE = "location_type"
    LOCATION = "location"
    COMPLAINT_CATEGORY = "complaint_category"
    COMPLAINT = "complaint"
    ORGANIZATION = "organization"
    ORG_COMPETENCE = "competence_organization"
    STATISTIC = "statistic"


class Action(str, Enum):
    ASSIGN = "assign"
    CREATE = "create"
    FOLLOW_UP = "follow_up"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    MANAGE = "manage"


# Format: "{resource}:{action}"
class Permissions:
    # --- USER ---
    USER_CREATE = f"{Resource.USER.value}:{Action.CREATE.value}"
    USER_READ   = f"{Resource.USER.value}:{Action.READ.value}"
    USER_UPDATE = f"{Resource.USER.value}:{Action.UPDATE.value}"
    USER_DELETE = f"{Resource.USER.value}:{Action.DELETE.value}"
    USER_MANAGE = f"{Resource.USER.value}:{Action.MANAGE.value}"

    # --- STAFF ---
    STAFF_CREATE = f"{Resource.STAFF.value}:{Action.CREATE.value}"
    STAFF_READ   = f"{Resource.STAFF.value}:{Action.READ.value}"
    STAFF_UPDATE = f"{Resource.STAFF.value}:{Action.UPDATE.value}"
    STAFF_DELETE = f"{Resource.STAFF.value}:{Action.DELETE.value}"
    STAFF_MANAGE = f"{Resource.STAFF.value}:{Action.MANAGE.value}"

    # --- ROLE ---
    ROLE_CREATE = f"{Resource.ROLE.value}:{Action.CREATE.value}"
    ROLE_READ   = f"{Resource.ROLE.value}:{Action.READ.value}"
    ROLE_UPDATE = f"{Resource.ROLE.value}:{Action.UPDATE.value}"
    ROLE_DELETE = f"{Resource.ROLE.value}:{Action.DELETE.value}"
    ROLE_MANAGE = f"{Resource.ROLE.value}:{Action.MANAGE.value}"

    # --- PERMISSION ---
    PERMISSION_CREATE = f"{Resource.PERMISSION.value}:{Action.CREATE.value}"
    PERMISSION_READ   = f"{Resource.PERMISSION.value}:{Action.READ.value}"
    PERMISSION_UPDATE = f"{Resource.PERMISSION.value}:{Action.UPDATE.value}"
    PERMISSION_DELETE = f"{Resource.PERMISSION.value}:{Action.DELETE.value}"
    PERMISSION_MANAGE = f"{Resource.PERMISSION.value}:{Action.MANAGE.value}"

    # --- LOCATION TYPE ---
    LOCATION_TYPE_CREATE = f"{Resource.LOCATION_TYPE.value}:{Action.CREATE.value}"
    LOCATION_TYPE_READ   = f"{Resource.LOCATION_TYPE.value}:{Action.READ.value}"
    LOCATION_TYPE_UPDATE = f"{Resource.LOCATION_TYPE.value}:{Action.UPDATE.value}"
    LOCATION_TYPE_DELETE = f"{Resource.LOCATION_TYPE.value}:{Action.DELETE.value}"
    LOCATION_TYPE_MANAGE = f"{Resource.LOCATION_TYPE.value}:{Action.MANAGE.value}"

    # --- LOCATION ---
    LOCATION_CREATE = f"{Resource.LOCATION.value}:{Action.CREATE.value}"
    LOCATION_READ   = f"{Resource.LOCATION.value}:{Action.READ.value}"
    LOCATION_UPDATE = f"{Resource.LOCATION.value}:{Action.UPDATE.value}"
    LOCATION_DELETE = f"{Resource.LOCATION.value}:{Action.DELETE.value}"
    LOCATION_MANAGE = f"{Resource.LOCATION.value}:{Action.MANAGE.value}"

    # --- COMPLAINT CATEGORY ---
    COMPLAINT_CAT_CREATE = f"{Resource.COMPLAINT_CATEGORY.value}:{Action.CREATE.value}"
    COMPLAINT_CAT_READ   = f"{Resource.COMPLAINT_CATEGORY.value}:{Action.READ.value}"
    COMPLAINT_CAT_UPDATE = f"{Resource.COMPLAINT_CATEGORY.value}:{Action.UPDATE.value}"
    COMPLAINT_CAT_DELETE = f"{Resource.COMPLAINT_CATEGORY.value}:{Action.DELETE.value}"
    COMPLAINT_CAT_MANAGE = f"{Resource.COMPLAINT_CATEGORY.value}:{Action.MANAGE.value}"

    # --- COMPLAINT ---
    COMPLAINT_ASSIGN = f"{Resource.COMPLAINT.value}:{Action.ASSIGN.value}"
    COMPLAINT_CREATE = f"{Resource.COMPLAINT.value}:{Action.CREATE.value}"
    COMPLAINT_FOLLOW_UP = f"{Resource.COMPLAINT.value}:{Action.FOLLOW_UP.value}"
    COMPLAINT_READ = f"{Resource.COMPLAINT.value}:{Action.READ.value}"
    COMPLAINT_UPDATE = f"{Resource.COMPLAINT.value}:{Action.UPDATE.value}"
    COMPLAINT_DELETE = f"{Resource.COMPLAINT.value}:{Action.DELETE.value}"
    COMPLAINT_MANAGE = f"{Resource.COMPLAINT.value}:{Action.MANAGE.value}"

    # --- ORGANIZATION ---
    ORG_CREATE = f"{Resource.ORGANIZATION.value}:{Action.CREATE.value}"
    ORG_READ = f"{Resource.ORGANIZATION.value}:{Action.READ.value}"
    ORG_UPDATE = f"{Resource.ORGANIZATION.value}:{Action.UPDATE.value}"
    ORG_DELETE = f"{Resource.ORGANIZATION.value}:{Action.DELETE.value}"
    ORG_MANAGE = f"{Resource.ORGANIZATION.value}:{Action.MANAGE.value}"

    # --- ORGANIZATION COMPETENCE ---
    COMPETENCE_ORG_CREATE = f"{Resource.ORG_COMPETENCE.value}:{Action.CREATE.value}"
    COMPETENCE_ORG_READ = f"{Resource.ORG_COMPETENCE.value}:{Action.READ.value}"
    COMPETENCE_ORG_UPDATE = f"{Resource.ORG_COMPETENCE.value}:{Action.UPDATE.value}"
    COMPETENCE_ORG_DELETE = f"{Resource.ORG_COMPETENCE.value}:{Action.DELETE.value}"
    COMPETENCE_ORG_MANAGE = f"{Resource.ORG_COMPETENCE.value}:{Action.MANAGE.value}"

    # --- STATISTIC ---
    STATISTIC_READ = f"{Resource.STATISTIC.value}:{Action.READ.value}"
    STATISTIC_MANAGE = f"{Resource.STATISTIC.value}:{Action.MANAGE.value}"

    @classmethod
    def get_all(cls):
        """Retourne la liste de toutes les permissions définies explicitement dans la classe"""
        return [
            getattr(cls, attr)
            for attr in dir(cls)
            if not attr.startswith('_') and not callable(getattr(cls, attr))
        ]



# Rôles prédéfinis
ROLE_PERMISSIONS = [
    {
        "role_code": "ADMIN",
        "label": "Administrator",
        "permissions": [
            Permissions.USER_MANAGE,
            Permissions.STAFF_MANAGE,
            Permissions.ROLE_MANAGE,
            Permissions.PERMISSION_MANAGE,
            Permissions.LOCATION_TYPE_MANAGE,
            Permissions.LOCATION_MANAGE,
            Permissions.COMPLAINT_CAT_MANAGE,
            Permissions.COMPLAINT_MANAGE,
            Permissions.ORG_MANAGE,
            Permissions.COMPETENCE_ORG_MANAGE,
            Permissions.STATISTIC_MANAGE
        ],
        "description": "Full system access with this role.",
    },

    {
        "role_code": "STAFF_MANAGER",
        "label": "Staff manager",
        "permissions": [
            Permissions.USER_READ,
            Permissions.USER_UPDATE,
            Permissions.STAFF_CREATE,
            Permissions.STAFF_READ,
            Permissions.STAFF_UPDATE,
            Permissions.STAFF_DELETE,
            Permissions.LOCATION_READ,
        ],
        "description": "Can manage staff, complaint and follow up on complaint.",
    },

    {
        "role_code": "STAFF",
        "label": "Staff member",
        "permissions": [
            Permissions.USER_READ,
            Permissions.STAFF_READ,
            Permissions.LOCATION_READ,
        ],
        "description": "Simple staff profile rôle.",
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