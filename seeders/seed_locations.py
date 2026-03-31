
from sqlalchemy.orm import Session
from src.locations.models import LocationType, Location
from core.database import SessionLocal


def init_location_types(db: Session):
    """Initialise les types de localisations par défaut"""

    types = [
        {
            "name": "region",
            "name_fr": "Région",
            "level": 1,
            "code_prefix": "RG",
            "display_order": 1,
            "description": "Plus grande division administrative (ex: Région Maritime)"
        },
        {
            "name": "prefecture",
            "name_fr": "Préfecture",
            "level": 2,
            "code_prefix": "PF",
            "display_order": 2,
            "description": "Division administrative de niveau 2 (ex: Préfecture de Golfe)"
        },
        {
            "name": "commune",
            "name_fr": "Commune",
            "level": 3,
            "code_prefix": "CM",
            "display_order": 3,
            "description": "Division administrative de niveau 3 (ex: Commune de Lomé)"
        },
        {
            "name": "canton",
            "name_fr": "Canton",
            "level": 4,
            "code_prefix": "CT",
            "display_order": 4,
            "description": "Division administrative de niveau 4 (ex: Canton d'Agoè)"
        },
        {
            "name": "quartier",
            "name_fr": "Quartier",
            "level": 5,
            "code_prefix": "QT",
            "display_order": 5,
            "description": "Plus petite division administrative (ex: Quartier Nyékonakpoè)"
        }
    ]

    for type_data in types:
        existing = db.query(LocationType).filter(LocationType.name == type_data["name"]).first()
        if not existing:
            location_type = LocationType(**type_data)
            db.add(location_type)
            print(f"✅ Ajout du type: {type_data['name_fr']}")

    db.commit()
    print("🎉 Initialisation des types de localisations terminée!")

