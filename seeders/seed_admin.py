import logging

from sqlalchemy.orm import Session

from core.config import settings
from src.users.controllers import RoleController
from src.users.schemas import RoleCreate

logger = logging.getLogger(__name__)

# Définition des rôles par défaut
DEFAULT_ROLES = [
    {"code": "ADMIN", "label": "Administrator", "description": "Full system access"},
    {"code": "AGENT", "label": "Support Agent", "description": "Can manage and follow up on complaints"},
    {"code": "USER", "label": "End User", "description": "Can submit and track their own complaints"},
]

def seed_roles(db: Session):
    """Insère les rôles par défaut s'ils n'existent pas."""
    for role_data in DEFAULT_ROLES:
        existing_role = RoleController().get_role_by_code(db, role_data["code"])
        if not existing_role:
            try:
                RoleController().create_role(db, RoleCreate(**role_data))
                logger.info(f"✅ Role {role_data['code']} seeded successfully.")
            except Exception as e:
                logger.error(f"❌ Error seeding role {role_data['code']}: {e}")
        else:
            logger.info(f"ℹ️ Role {role_data['code']} already exists. Skipping.")


def seed_admin_user(db: Session):
    from src.users.models import User

    admin_email = "admin@system.com"
    admin_exists = db.query(User).filter(User.email == admin_email).first()

    if not admin_exists:
        hashed_password = User.hash_password(settings.ADMIN_PASSWORD)

        # todo: replace static access with .env access
        new_admin = User(
            email=admin_email,
            first_name="System",
            last_name="Admin",
            hashed_password=hashed_password,
            role_code="ADMIN",
            is_active=True,
            is_profile_completed=True
        )
        db.add(new_admin)
        db.commit()
        logger.info(f"👤 Super-admin created: {admin_email}")