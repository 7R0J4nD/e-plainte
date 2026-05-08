import logging

from sqlalchemy.orm import Session

from core.config import settings


logger = logging.getLogger(__name__)

# Définition des rôles par défaut
DEFAULT_ROLES = [
    {"code": "ADMIN", "label": "Administrator", "description": "Full system access"},
    {"code": "AGENT", "label": "Support Agent", "description": "Can manage and follow up on complaints"},
    {"code": "USER", "label": "End User", "description": "Can submit and track their own complaints"},
]

def seed_roles(db: Session):
    """Insère les rôles par défaut s'ils n'existent pas."""

    from core.services.role import RoleController
    from core.schemas.role import RoleCreate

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
            is_system_user=True,
            email=admin_email,
            first_name="Admin",
            last_name="System",
            hashed_password=hashed_password,
            role_code="ADMIN",
            is_active=True,
            is_profile_completed=True
        )
        db.add(new_admin)
        db.commit()
        logger.info(f"👤 Super-admin created: {admin_email}")


def seed_user_user(db: Session):
    from src.users.models import User

    user_email = "user@system.com"
    user_exists = db.query(User).filter(User.email == user_email).first()

    if not user_exists:
        # todo: replace static access with .env access
        hashed_password = User.hash_password("password")

        # todo: replace static access with .env access
        new_user = User(
            is_system_user=True,
            email=user_email,
            first_name="User",
            last_name="System",
            hashed_password=hashed_password,
            role_code="USER",
            is_active=True,
            is_profile_completed=True
        )
        db.add(new_user)
        db.commit()
        logger.info(f"👤 End-user created: {user_email}")