import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from core.config import settings
from core.database import engine, Base
from core.extensions import configure_cors

# Import obligatoire de tous les modèles pour que Base.metadata les voit


# ... importez les autres modules ici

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
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Base de données PostgreSQL initialisée avec succès")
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
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
    )

    # Configuration des extensions (CORS, Middlewares, etc.)
    configure_cors(app)

    # --- Root Endpoint ---
    @app.get("/", response_model=dict, tags=["Health"])
    async def root():
        """Point d'entrée racine pour vérifier l'état de l'API."""
        return {
            "message": f"Welcome to {settings.PROJECT_NAME}",
            "version": settings.VERSION,
            "status": "online",
            "documentation": "/docs" if settings.DEBUG else "Disabled in production"
        }

    # Inclusion des routes par modules
    #from src.geography.routes import router as geo_router
    # from src.complaints.routes import router as complaints_router

    #app.include_router(geo_router, prefix="/api/v1/geography", tags=["Geography"])
    # app.include_router(complaints_router, prefix="/api/v1/complaints", tags=["Complaints"])

    return app