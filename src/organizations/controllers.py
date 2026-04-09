
from sqlalchemy.orm import Session

from src.locations.models import Location
from .models import Organization, OrganizationCompetence
from .schemas import OrganizationCreate, OrganizationUpdate
from utilities.exceptions import RessourceNotFoundException, RessourceAlreadyExistsException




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
        db_organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if db_organization:
            db.delete(db_organization)
            db.commit()
            return True
        return False