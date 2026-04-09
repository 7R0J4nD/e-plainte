# scripts/seed_locations_togo.py
"""
Seeder pour initialiser la structure administrative du Togo
Hiérarchie: Régions -> Préfectures -> Communes -> Cantons -> Quartiers/Villages
"""
from sqlalchemy.orm import Session
from core.database import SessionLocal
from src.locations.models import LocationType, Location
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_location_types(db: Session):
    """Crée les types de localisations pour le Togo"""

    types_data = [
        {
            "name": "region",
            "name_fr": "Région",
            "level": 1,
            "code_prefix": "RG",
            "description": "5 régions administratives du Togo"
        },
        {
            "name": "prefecture",
            "name_fr": "Préfecture",
            "level": 2,
            "code_prefix": "PF",
            "description": "Préfectures et communes à statut particulier"
        },
        {
            "name": "commune",
            "name_fr": "Commune",
            "level": 3,
            "code_prefix": "CM",
            "description": "Communes urbaines et rurales"
        },
        {
            "name": "canton",
            "name_fr": "Canton",
            "level": 4,
            "code_prefix": "CT",
            "description": "Cantons administratifs"
        },
        {
            "name": "quartier",
            "name_fr": "Quartier",
            "level": 5,
            "code_prefix": "QT",
            "description": "Quartiers, villages ou lieux-dits"
        }
    ]

    created_types = {}
    for type_data in types_data:
        existing = db.query(LocationType).filter(
            LocationType.name == type_data["name"]
        ).first()

        if existing:
            logger.info(f"ℹ️ Type '{type_data['name_fr']}' existe déjà")
            created_types[type_data["name"]] = existing
        else:
            location_type = LocationType(**type_data)
            db.add(location_type)
            db.flush()
            created_types[type_data["name"]] = location_type
            logger.info(f"✅ Type '{type_data['name_fr']}' créé")

    db.commit()
    return created_types


def seed_regions(db: Session, region_type: LocationType):
    """Crée les 5 régions du Togo"""

    regions_data = [
        {"name": "Maritime", "code": "RG01"},
        {"name": "Plateaux", "code": "RG02"},
        {"name": "Centrale", "code": "RG03"},
        {"name": "Kara", "code": "RG04"},
        {"name": "Savanes", "code": "RG05"}
    ]

    created_regions = {}
    for region_data in regions_data:
        existing = db.query(Location).filter(
            Location.type_id == region_type.id,
            Location.code == region_data["code"]
        ).first()

        if existing:
            logger.info(f"ℹ️ Région '{region_data['name']}' existe déjà")
            created_regions[region_data["name"]] = existing
        else:
            region = Location(
                name=region_data["name"],
                type_id=region_type.id,
                code=region_data["code"],
                parent_id=None,
            )
            db.add(region)
            db.flush()
            created_regions[region_data["name"]] = region
            logger.info(f"✅ Région '{region_data['name']}' créée")

    db.commit()
    return created_regions


def seed_prefectures(db: Session, prefecture_type: LocationType, regions: dict):
    """Crée les préfectures pour chaque région"""

    prefectures_data = {
        "Maritime": [
            {"name": "Golfe", "code": "PF01"},
            {"name": "Lacs", "code": "PF02"},
            {"name": "Vo", "code": "PF03"},
            {"name": "Yoto", "code": "PF04"},
            {"name": "Zio", "code": "PF05"},
            {"name": "Avé", "code": "PF06"},
            {"name": "Bas-Mono", "code": "PF07"}
        ],
        "Plateaux": [
            {"name": "Agou", "code": "PF08"},
            {"name": "Amou", "code": "PF09"},
            {"name": "Danyi", "code": "PF10"},
            {"name": "Est-Mono", "code": "PF11"},
            {"name": "Haho", "code": "PF12"},
            {"name": "Kloto", "code": "PF13"},
            {"name": "Moyen-Mono", "code": "PF14"},
            {"name": "Ogou", "code": "PF15"},
            {"name": "Wawa", "code": "PF16"}
        ],
        "Centrale": [
            {"name": "Blitta", "code": "PF17"},
            {"name": "Mô", "code": "PF18"},
            {"name": "Sotouboua", "code": "PF19"},
            {"name": "Tchamba", "code": "PF20"},
            {"name": "Tchaudjo", "code": "PF21"}
        ],
        "Kara": [
            {"name": "Assoli", "code": "PF22"},
            {"name": "Bassar", "code": "PF23"},
            {"name": "Binah", "code": "PF24"},
            {"name": "Dankpen", "code": "PF25"},
            {"name": "Doufelgou", "code": "PF26"},
            {"name": "Kéran", "code": "PF27"},
            {"name": "Kozah", "code": "PF28"}
        ],
        "Savanes": [
            {"name": "Kpendjal", "code": "PF29"},
            {"name": "Oti", "code": "PF30"},
            {"name": "Tandjouaré", "code": "PF31"},
            {"name": "Tone", "code": "PF32"},
            {"name": "Cinkassé", "code": "PF33"}
        ]
    }

    created_prefectures = {}
    for region_name, prefectures in prefectures_data.items():
        region = regions.get(region_name)
        if not region:
            logger.warning(f"⚠️ Région '{region_name}' non trouvée")
            continue

        for prefecture_data in prefectures:
            existing = db.query(Location).filter(
                Location.type_id == prefecture_type.id,
                Location.code == prefecture_data["code"]
            ).first()

            if existing:
                logger.info(f"ℹ️ Préfecture '{prefecture_data['name']}' existe déjà")
                key = f"{region_name}_{prefecture_data['name']}"
                created_prefectures[key] = existing
            else:
                prefecture = Location(
                    name=prefecture_data["name"],
                    type_id=prefecture_type.id,
                    code=prefecture_data["code"],
                    parent_id=region.id
                )
                db.add(prefecture)
                db.flush()
                key = f"{region_name}_{prefecture_data['name']}"
                created_prefectures[key] = prefecture
                logger.info(f"✅ Préfecture '{prefecture_data['name']}' créée dans {region_name}")

    db.commit()
    return created_prefectures


def seed_communes(db: Session, commune_type: LocationType, prefectures: dict):
    """Crée les communes principales pour chaque préfecture"""

    # Données simplifiées - vous pouvez les enrichir
    communes_data = {
        "Maritime_Golfe": [
            {"name": "Lomé", "code": "CM001"},
            {"name": "Agoè-Nyivé", "code": "CM002"},
            {"name": "Adakpamé", "code": "CM003"}
        ],
        "Maritime_Lacs": [
            {"name": "Aného", "code": "CM004"},
            {"name": "Agbodrafo", "code": "CM005"}
        ],
        "Plateaux_Kloto": [
            {"name": "Kpalimé", "code": "CM006"},
            {"name": "Agou-Nyogbo", "code": "CM007"}
        ],
        "Kara_Kozah": [
            {"name": "Kara", "code": "CM008"},
            {"name": "Pya", "code": "CM009"}
        ],
        "Savanes_Tone": [
            {"name": "Dapaong", "code": "CM010"},
            {"name": "Tandjouaré", "code": "CM011"}
        ]
    }

    created_communes = {}
    for prefecture_key, communes in communes_data.items():
        prefecture = prefectures.get(prefecture_key)
        if not prefecture:
            logger.warning(f"⚠️ Préfecture '{prefecture_key}' non trouvée")
            continue

        for commune_data in communes:
            existing = db.query(Location).filter(
                Location.type_id == commune_type.id,
                Location.code == commune_data["code"]
            ).first()

            if existing:
                logger.info(f"ℹ️ Commune '{commune_data['name']}' existe déjà")
                key = f"{prefecture_key}_{commune_data['name']}"
                created_communes[key] = existing
            else:
                commune = Location(
                    name=commune_data["name"],
                    type_id=commune_type.id,
                    code=commune_data["code"],
                    parent_id=prefecture.id,
                )
                db.add(commune)
                db.flush()
                key = f"{prefecture_key}_{commune_data['name']}"
                created_communes[key] = commune
                logger.info(f"✅ Commune '{commune_data['name']}' créée")

    db.commit()
    return created_communes


def seed_quartiers_lome(db: Session, quartier_type: LocationType, communes: dict):
    """Crée les quartiers de Lomé"""

    lome_commune_key = "Maritime_Golfe_Lomé"
    lome_commune = communes.get(lome_commune_key)

    if not lome_commune:
        logger.warning("⚠️ Commune de Lomé non trouvée")
        return

    quartiers_lome = [
        {"name": "Nyékonakpoè", "code": "QT001", "latitude": 6.1256, "longitude": 1.2254},
        {"name": "Bè", "code": "QT002", "latitude": 6.1300, "longitude": 1.2200},
        {"name": "Adakpamé", "code": "QT003", "latitude": 6.1350, "longitude": 1.2150},
        {"name": "Kodjoviakopé", "code": "QT004", "latitude": 6.1200, "longitude": 1.2300},
        {"name": "Agoè", "code": "QT005", "latitude": 6.1400, "longitude": 1.2100},
        {"name": "Tokoin", "code": "QT006", "latitude": 6.1450, "longitude": 1.2250},
        {"name": "Doumasséssé", "code": "QT007", "latitude": 6.1500, "longitude": 1.2200},
        {"name": "Hédzranawoé", "code": "QT008", "latitude": 6.1550, "longitude": 1.2350},
        {"name": "Amoutivé", "code": "QT009", "latitude": 6.1600, "longitude": 1.2400},
        {"name": "Djankincomé", "code": "QT010", "latitude": 6.1650, "longitude": 1.2450}
    ]

    for quartier_data in quartiers_lome:
        existing = db.query(Location).filter(
            Location.type_id == quartier_type.id,
            Location.code == quartier_data["code"]
        ).first()

        if existing:
            logger.info(f"ℹ️ Quartier '{quartier_data['name']}' existe déjà")
        else:
            quartier = Location(
                name=quartier_data["name"],
                type_id=quartier_type.id,
                code=quartier_data["code"],
                parent_id=lome_commune.id,
                latitude=quartier_data["latitude"],
                longitude=quartier_data["longitude"],
            )
            db.add(quartier)
            logger.info(f"✅ Quartier '{quartier_data['name']}' créé")

    db.commit()


def seed_cantons(db: Session, canton_type: LocationType, prefectures: dict):
    """Crée quelques cantons pour les préfectures"""

    cantons_data = {
        "Maritime_Golfe": [
            {"name": "Canton de Lomé", "code": "CT001"},
            {"name": "Canton d'Agoè", "code": "CT002"}
        ],
        "Plateaux_Kloto": [
            {"name": "Canton de Kpalimé", "code": "CT003"},
            {"name": "Canton d'Agou", "code": "CT004"}
        ],
        "Kara_Kozah": [
            {"name": "Canton de Kara", "code": "CT005"},
            {"name": "Canton de Pya", "code": "CT006"}
        ]
    }

    for prefecture_key, cantons in cantons_data.items():
        prefecture = prefectures.get(prefecture_key)
        if not prefecture:
            logger.warning(f"⚠️ Préfecture '{prefecture_key}' non trouvée")
            continue

        for canton_data in cantons:
            existing = db.query(Location).filter(
                Location.type_id == canton_type.id,
                Location.code == canton_data["code"]
            ).first()

            if existing:
                logger.info(f"ℹ️ Canton '{canton_data['name']}' existe déjà")
            else:
                canton = Location(
                    name=canton_data["name"],
                    type_id=canton_type.id,
                    code=canton_data["code"],
                    parent_id=prefecture.id
                )
                db.add(canton)
                logger.info(f"✅ Canton '{canton_data['name']}' créé")

    db.commit()


def seed_togo_locations(db: Session):
    """Fonction principale pour seed toutes les localisations du Togo"""

    #db = SessionLocal()

    try:
        logger.info("🏁 Début du seeding des localisations du Togo...")

        # 1. Créer les types de localisations
        location_types = create_location_types(db)

        # 2. Créer les régions
        regions = seed_regions(db, location_types["region"])

        # 3. Créer les préfectures
        prefectures = seed_prefectures(db, location_types["prefecture"], regions)

        # 4. Créer les communes
        communes = seed_communes(db, location_types["commune"], prefectures)

        # 5. Créer les cantons (optionnel)
        seed_cantons(db, location_types["canton"], prefectures)

        # 6. Créer les quartiers (pour Lomé)
        seed_quartiers_lome(db, location_types["quartier"], communes)

        logger.info("🎉 Seeding des localisations du Togo terminé avec succès!")

        # Afficher un résumé
        logger.info("\n📊 RÉSUMÉ:")
        logger.info(f"  - Types de localisations: {db.query(LocationType).count()}")
        logger.info(
            f"  - Régions: {db.query(Location).filter(Location.type_id == location_types['region'].id).count()}")
        logger.info(
            f"  - Préfectures: {db.query(Location).filter(Location.type_id == location_types['prefecture'].id).count()}")
        logger.info(
            f"  - Communes: {db.query(Location).filter(Location.type_id == location_types['commune'].id).count()}")
        logger.info(
            f"  - Cantons: {db.query(Location).filter(Location.type_id == location_types['canton'].id).count()}")
        logger.info(
            f"  - Quartiers: {db.query(Location).filter(Location.type_id == location_types['quartier'].id).count()}")
        logger.info(f"  - TOTAL: {db.query(Location).count()} localisations")

    except Exception as e:
        logger.error(f"❌ Erreur lors du seeding: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def clear_all_locations(db: Session):
    """Supprime toutes les localisations et types (utiliser avec précaution)"""

    confirm = input("⚠️ Voulez-vous vraiment supprimer TOUTES les localisations et types ? (oui/non): ")
    if confirm.lower() == "oui":
        # Supprimer dans l'ordre inverse pour éviter les conflits de clés étrangères
        db.query(Location).delete()
        db.query(LocationType).delete()
        db.commit()
        logger.info("🗑️ Toutes les localisations et types ont été supprimés")
    else:
        logger.info("Opération annulée")

"""
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--clear":
        db = SessionLocal()
        try:
            clear_all_locations(db)
        finally:
            db.close()
    else:
        seed_togo_locations()"""