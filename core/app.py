from datetime import datetime, date

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from seeders.seed_admin import seed_roles, seed_admin_user
from seeders.seed_locations import seed_togo_locations
from src import router as main_route

from utilities.dependencies import get_current_user

from core.middleware.permission_logging import PermissionLoggingMiddleware
from core.services.permission_service import PermissionService
from core.config import settings
from core.database import engine, Base, SessionLocal, get_db
from core.extensions import configure_cors





logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gère le cycle de vie de l'application (Startup/Shutdown)."""

    # --- STARTUP ---
    logger.info(f"🚀 Démarrage de {settings.PROJECT_NAME}")

    try:
        """
        Création des tables PostgreSQL si elles n'existent pas
        Note: Dans un environnement async, on pourrait utiliser un moteur async,
        mais ici on reste sur le create_all standard de SQLAlchemy.
        """
        from src.complaints.models import Complaint, ComplaintCategory
        print(Base.metadata.tables.keys())

        Base.metadata.create_all(bind=engine)
        logger.info("✅ Base de données PostgreSQL initialisée avec succès")

        # 2. Exécution du Seeding
        db = SessionLocal()

        try:
            seed_roles(db)
            seed_admin_user(db)
            seed_togo_locations(db)

        finally:
            db.close()

    except Exception as e:
        logger.error(f"❌ Erreur lors de l'initialisation de la BD : {e}")
        raise e

    yield

    # --- SHUTDOWN ---
    logger.info("👋 Arrêt de l'application et fermeture des ressources")


def create_app() -> FastAPI:
    """Factory pour créer l'instance FastAPI."""

    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="1.0.0",
        description="Système de Gestion des Plaintes - API Modulaire",
        lifespan=lifespan,
        docs_url="/api/v1/docs" if settings.DEBUG else None,
        redoc_url="/api/v1/redoc" if settings.DEBUG else None,
    )

    # Configuration des extensions (CORS, Middlewares, etc.)
    configure_cors(app)
    # Ajouter le middleware
    app.add_middleware(PermissionLoggingMiddleware)

    @app.on_event("startup")
    async def startup_event():
        # Initialiser les permissions au démarrage
        db = next(get_db())
        PermissionService.init_default_permissions(db)

    # --- Root Endpoint ---
    @app.get("/api/v1", response_model=dict, tags=["Health"])
    async def root():
        """Point d'entrée racine pour vérifier l'état de l'API."""
        return {
            "message": f"Welcome to {settings.PROJECT_NAME}",
            "timestamp": datetime.now().time().isoformat(),
            "date": date.today().isoformat(),
            "version": settings.VERSION,
            "status": "online",
            "documentation": "/api/v1/docs" if settings.DEBUG else "Disabled in production"
        }

    # Inclusion des routes par modules
    app.include_router(main_route)

    return app