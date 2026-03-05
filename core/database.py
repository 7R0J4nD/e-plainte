import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from core.config import settings

# Configuration du logger pour le tracking des requêtes SQL en mode debug
logger = logging.getLogger(__name__)

# 1. Création de l'engin SQLAlchemy
# L'URL est récupérée depuis les settings (ex: postgresql://user:pass@localhost/db)
engine = create_engine(
    settings.DB_URL,
    # pool_pre_ping: vérifie si la connexion est vivante avant de l'utiliser
    # (très utile pour éviter les erreurs "server closed the connection")
    pool_pre_ping=True,
    # echo=True affichera tout le SQL généré dans la console si vous êtes en mode debug
    echo=settings.DEBUG
)

# 2. Configuration de la factory de session
# autocommit/autoflush à False pour garder un contrôle manuel sur les transactions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Classe de base pour tous les modèles
# Chaque modèle dans src/*/models.py devra hériter de cette classe
Base = declarative_base()


def get_db():
    """
    Dependency Generator pour FastAPI.
    Utilisation: def route(db: Session = Depends(get_db)):

    Cette fonction garantit qu'une session est ouverte pour chaque requête
    et fermée automatiquement une fois la requête terminée, même en cas d'erreur.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()