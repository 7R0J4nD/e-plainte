from sqlalchemy.orm import Session
from .models import Organization
from .schemas import OrganizationCreate




class OrganizationController:
    @staticmethod
    def get_all(db: Session):
        return db.query(Organization).all()

    @staticmethod
    def create(db: Session, org_in: OrganizationCreate):
        db_org = Organization(**org_in.model_dump())
        db.add(db_org)
        db.commit()
        db.refresh(db_org)
        return db_org