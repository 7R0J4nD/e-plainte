
from sqlalchemy.orm import Session
from .models import Organization
from .schemas import OrganizationCreate, OrganizationUpdate
from utilities.exceptions import RessourceNotFoundException, RessourceAlreadyExistsException




class OrganizationController:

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
        allowed_fields = {"name", "code", "description", "region_id", "prefecture_id"}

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