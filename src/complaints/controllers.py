import datetime
import uuid
from typing import Optional
from sqlalchemy.orm import Session

from utilities.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException
from .models import Complaint, ComplaintStatus, ComplaintCategory
from .schemas import ComplaintCreate, ComplaintCategoryCreate, ComplaintCategoryUpdate

from src.organizations.models import Organization




class ComplaintCategoryController:
    @staticmethod
    def _retrieve_complaint_category(db: Session, complaint_cat_id: Optional[int] = None, all_cat: bool = False):
        if not all_cat:
            return db.query(ComplaintCategory).filter(ComplaintCategory.id == complaint_cat_id).first()

        return db.query(ComplaintCategory).filter()

    @staticmethod
    def create_category(db: Session, data: ComplaintCategoryCreate):
        db_complaint_cat = db.query(ComplaintCategory).filter(ComplaintCategory.name == data.name.lower()).first()
        if db_complaint_cat:
            raise RessourceAlreadyExistsException

        new_complaint_cat = ComplaintCategory(**data.model_dump())
        db.add(new_complaint_cat)
        db.commit()
        db.refresh(new_complaint_cat)
        return new_complaint_cat

    @staticmethod
    def get_all_complaints_category(db: Session):
        return ComplaintCategoryController._retrieve_complaint_category(db=db, all_cat=True)

    @staticmethod
    def get_complaints_category(db: Session, complaint_cat_id: int):
        cat_complaint = ComplaintCategoryController._retrieve_complaint_category(db=db, complaint_cat_id=complaint_cat_id)

        if not cat_complaint:
            raise RessourceNotFoundException
        return cat_complaint

    @staticmethod
    def update_category(db: Session, update_data: ComplaintCategoryUpdate, complaint_cat_id: int):
        allowed_fields = {"name", "description"}
        cat = ComplaintCategoryController._retrieve_complaint_category(db=db, complaint_cat_id=complaint_cat_id)
        if not cat:
            raise RessourceNotFoundException

        update = update_data.model_dump(exclude_unset=True)
        for key, value in update.items():
            if key in allowed_fields:
                setattr(cat, key, value)

        db.commit()
        db.refresh(cat)
        return cat

    @staticmethod
    def delete_category(db: Session, cat_complaint_id: int):
        db_cat_complaint = db.query(ComplaintCategory).filter(ComplaintCategory.id == cat_complaint_id).first()
        if db_cat_complaint:
            db.delete(db_cat_complaint)
            db.commit()
            return True

        raise RessourceNotFoundException














class ComplaintController:
    @staticmethod
    def generate_reference(db: Session):
        year = datetime.datetime.now().year
        count = db.query(Complaint).count()
        return f"CP-{year}-{count + 1:04d}"

    # Dans src/complaints/controllers.py

    @staticmethod
    def find_organization_by_recursive_location(db: Session, location_id: int, subcategory_id: int):
        """
        Remonte l'arbre des locations pour trouver l'organisation responsable.
        """
        current_loc_id = location_id

        while current_loc_id is not None:
            # 1. Chercher si une organisation a compétence sur CETTE location précise
            competence = db.query(OrganizationCompetence).filter(
                OrganizationCompetence.subcategory_id == subcategory_id,
                OrganizationCompetence.location_id == current_loc_id
            ).first()

            if competence:
                return competence.organization_id

            # 2. Sinon, on récupère le parent pour la prochaine itération
            current_loc = db.query(Location).filter(Location.id == current_loc_id).first()
            current_loc_id = current_loc.parent_id if current_loc else None

        # 3. Si rien trouvé au niveau local/régional, chercher le niveau National (location_id=None)
        national_comp = db.query(OrganizationCompetence).filter(
            OrganizationCompetence.subcategory_id == subcategory_id,
            OrganizationCompetence.location_id == None
        ).first()

        return national_comp.organization_id if national_comp else None

    @staticmethod
    def create_complaint(db: Session, citizen_id: str, data: ComplaintCreate):
        # 1. Générer la référence unique
        ref = ComplaintController.generate_reference(db)

        # 2. Création de l'objet
        db_complaint = Complaint(
            reference=ref,
            citizen_id=citizen_id,
            **data.model_dump()
        )

        # 3. TODO: Logique d'assignation automatique à une organisation
        # basée sur le district_id et la subcategory_id

        db.add(db_complaint)
        db.commit()
        db.refresh(db_complaint)
        return db_complaint