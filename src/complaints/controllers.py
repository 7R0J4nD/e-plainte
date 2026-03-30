import datetime
import uuid
from sqlalchemy.orm import Session
from .models import Complaint, ComplaintStatus
from .schemas import ComplaintCreate

from src.organizations.models import Organization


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