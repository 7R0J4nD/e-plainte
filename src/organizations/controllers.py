
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from src.locations.models import Location
from src.complaints.models import ComplaintCategory
from .models import Organization, OrganizationCompetence
from .schemas import OrganizationCreate, OrganizationUpdate, OrganizationCompetenceCreate
from core.exceptions import RessourceNotFoundException, RessourceAlreadyExistsException, UnprocessableActionException




class OrganizationController:

    @staticmethod
    def find_organization_by_recursive_location(db: Session, location_id: int, category_id: int):
        """
        Remonte l'arbre des locations pour trouver l'organisation responsable.
        """
        current_loc_id = location_id

        while current_loc_id is not None:
            # 1. Chercher si une organisation a compétence sur CETTE location précise
            competence = db.query(OrganizationCompetence).filter(
                OrganizationCompetence.category_id == category_id,
                OrganizationCompetence.location_id == current_loc_id
            ).first()

            if competence:
                return competence.organization_id

            # 2. Sinon, on récupère le parent pour la prochaine itération
            current_loc = db.query(Location).filter(Location.id == current_loc_id).first()
            current_loc_id = current_loc.parent_id if current_loc else None

        # 3. Si rien trouvé au niveau local/régional, chercher le niveau National (location_id=None)
        national_comp = db.query(OrganizationCompetence).filter(
            OrganizationCompetence.category_id == category_id,
            OrganizationCompetence.location_id is None
        ).first()

        return national_comp.organization_id if national_comp else None

    @staticmethod
    def find_responsible_organization(db: Session, location_id: int, category_id: int):
        """
        Cherche l'organisation compétente en remontant la hiérarchie géo.
        """
        # 1. Récupérer la location
        current_location = db.query(Location).filter(Location.id == location_id).first()
        if not current_location:
            return None

        # 2. Remonter la hiérarchie pour trouver les parents
        # On récupère les IDs de la hiérarchie (du plus spécifique au plus général)
        hierarchy_ids = []
        current = current_location
        while current:
            hierarchy_ids.append(current.id)
            current = db.query(Location).filter(Location.id == current.parent_id).first() if current.parent_id else None

        # 3. Chercher une compétence en parcourant la hiérarchie (du plus spécifique au plus général)
        competence = None
        for loc_id in hierarchy_ids:
            competence = db.query(OrganizationCompetence).filter(
                OrganizationCompetence.category_id == category_id,
                OrganizationCompetence.location_id == loc_id
            ).first()
            if competence:
                break

        # 4. Sinon, chercher une organisation nationale (sans zone spécifique)
        if not competence:
            competence = db.query(OrganizationCompetence).filter(
                OrganizationCompetence.category_id == category_id,
                OrganizationCompetence.location_id is None
            ).first()

        return competence.organization_id if competence else None

    @staticmethod
    def get_organization(db: Session, org_id: int):
        org = db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise RessourceNotFoundException

        return org

    @staticmethod
    def get_all(db: Session):
        return db.query(Organization).all()

    @staticmethod
    def get_tree(db: Session):
        """Récupère uniquement les organisations racines (celles sans parents)."""
        return db.query(Organization).filter(Organization.parent_id is None).all()

    @staticmethod
    def get_by_parent(db: Session, parent_id: int):
        """Récupère les sous-organisations d'un parent spécifique."""
        return db.query(Organization).filter(Organization.parent_id == parent_id).all()

    @staticmethod
    def create(db: Session, org_in: OrganizationCreate):

        db_org = db.query(Organization).filter(Organization.code == org_in.code.upper()).first()
        if db_org:
            raise RessourceAlreadyExistsException

        new_org = Organization(**org_in.model_dump())
        db.add(new_org)
        db.commit()
        db.refresh(new_org)
        return new_org

    @staticmethod
    def update_organization(db: Session, org_id: int, org_in: OrganizationUpdate):
        allowed_fields = {"name", "code", "description", "location_id"}

        db_org = db.query(Organization).filter(Organization.id == org_id).first()
        if not db_org:
            raise RessourceNotFoundException

        update_data = org_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(db_org, key, value)

        db.commit()
        db.refresh(db_org)
        return db_org

    @staticmethod
    def delete_organization(db: Session, organization_id: int):
        from ..users.models import Staff
        # 1. Vérifier si l'organisation existe
        db_organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if not db_organization:
            raise RessourceNotFoundException

        # 2. Vérifier si l'organisation contient des membres de staff
        staff_exists = db.query(Staff).filter(Staff.organization_id == organization_id).first() is not None
        if staff_exists:
            raise UnprocessableActionException(
                "Impossible de supprimer : cette organisation contient encore des membres du personnel."
            )

        # 3. Suppression si toutes les conditions sont remplies
        db.delete(db_organization)
        db.commit()
        return True

    @staticmethod
    def membership(db: Session, org_id: int):
        db_org = OrganizationController.get_organization(db, org_id)

        return db_org.staff_members






class CompetenceController:
    @staticmethod
    def assign_competence_old(db: Session, data: OrganizationCompetenceCreate):
        # Vérifier si la règle existe déjà pour éviter les doublons
        existing = db.query(OrganizationCompetence).filter(
            OrganizationCompetence.organization_id == data.organization_id,
            OrganizationCompetence.category_id == data.category_id,
            OrganizationCompetence.location_id == data.location_id
        ).first()

        if existing:
            #:todo existe
            return existing

        new_rule = OrganizationCompetence(**data.model_dump())
        db.add(new_rule)
        db.commit()
        db.refresh(new_rule)

        #:todo sortie à revoir
        #new_rule.organization_name = new_rule.organization.name
        #new_rule.category_name = new_rule.category.name
        #new_rule.location_name = new_rule.location.name

        return new_rule



    @staticmethod
    def assign_competence(db: Session, data: OrganizationCompetenceCreate) -> OrganizationCompetence:
        # 1. Vérification des doublons
        existing = db.query(OrganizationCompetence).filter(
            OrganizationCompetence.organization_id == data.organization_id,
            OrganizationCompetence.category_id == data.category_id,
            OrganizationCompetence.location_id == data.location_id
        ).first()

        if existing:
            # Recharger avec les relations pour le schéma de sortie
            return db.query(OrganizationCompetence).options(
                joinedload(OrganizationCompetence.organization),
                joinedload(OrganizationCompetence.category),
                joinedload(OrganizationCompetence.location)
            ).filter(OrganizationCompetence.id == existing.id).first()

        # 2. Création de la nouvelle règle
        new_rule = OrganizationCompetence(**data.model_dump())
        db.add(new_rule)
        db.commit()

        # 3. Rechargement forcé avec toutes les relations incluses
        return db.query(OrganizationCompetence).options(
            joinedload(OrganizationCompetence.organization),
            joinedload(OrganizationCompetence.category),
            joinedload(OrganizationCompetence.location)
        ).filter(OrganizationCompetence.id == new_rule.id).first()

    @staticmethod
    def get_all_competences_old(db: Session):
        return db.query(OrganizationCompetence).all()

    @staticmethod
    def get_all_competences(db: Session, skip: int = 0, limit: int = 10, search: str = None):
        # 1. Base de la requête avec chargement immédiat des relations (Eager Loading)
        query = db.query(OrganizationCompetence).options(
            joinedload(OrganizationCompetence.organization),
            joinedload(OrganizationCompetence.category),
            joinedload(OrganizationCompetence.location)
        )

        # 2. Filtrage par mot-clé (Recherche textuelle)
        if search:
            search_filter = f"%{search}%"
            query = query.join(OrganizationCompetence.organization) \
                .join(OrganizationCompetence.category) \
                .filter(
                or_(
                    OrganizationCompetence.label.ilike(search_filter),
                    Organization.name.ilike(search_filter),  # Adaptez selon le nom du champ dans Organization
                    ComplaintCategory.name.ilike(search_filter)  # Adaptez selon le nom du champ dans ComplaintCategory
                )
            )

        # 3. Pagination et exécution
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def delete_competence(db: Session, competence_id: int):
        rule = db.query(OrganizationCompetence).filter(OrganizationCompetence.id == competence_id).first()
        if not rule:
            return False
        db.delete(rule)
        db.commit()
        return True