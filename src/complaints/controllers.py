import datetime
import uuid
from typing import Optional, Any

from fastapi import UploadFile
from sqlalchemy.orm import Session

from core.storage import save_upload_file
from utilities.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

from .models import Complaint, ComplaintStatus, ComplaintCategory, ComplaintAttachment, ComplaintTimeline
from src.organizations.controllers import OrganizationController
from .schemas import ComplaintAuthCreate, ComplaintCategoryCreate, ComplaintCategoryUpdate, TimelineCreate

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

    @staticmethod
    def create_complaint(db: Session, data: Any, citizen_id: str = None, **extra_info):
        ref = ComplaintController.generate_reference(db)

        # --- ASSIGNATION AUTOMATIQUE ---
        org_id = OrganizationController.find_responsible_organization(
            db, data.location_id, data.category_id
        )

        db_complaint = Complaint(
            reference=ref,
            citizen_id=citizen_id,
            organization_id=org_id,
            **data.model_dump(),
            **extra_info  # Injecte email/nom si connecté
        )

        db.add(db_complaint)
        db.commit()
        db.refresh(db_complaint)
        return db_complaint

    @staticmethod
    def add_timeline_entry(db: Session, complaint_id: int, user_id: str, data: TimelineCreate,
                           event_type: str = "COMMENT"):
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not complaint:
            return None

        old_status = complaint.status

        # 1. Si un nouveau statut est fourni, on met à jour la plainte
        if data.new_status and data.new_status != old_status:
            complaint.status = data.new_status
            event_type = "STATUS_CHANGE"

        # 2. Créer l'entrée dans la timeline
        new_entry = ComplaintTimeline(
            complaint_id=complaint_id,
            user_id=user_id,
            event_type=event_type,
            content=data.content,
            old_status=old_status if event_type == "STATUS_CHANGE" else None,
            new_status=data.new_status,
            is_internal=data.is_internal
        )

        db.add(new_entry)
        db.commit()
        db.refresh(new_entry)
        return new_entry




class MediaController:
    @staticmethod
    def add_attachment(db: Session, complaint_id: int, file: UploadFile):
        file_path = save_upload_file(file)

        db_attachment = ComplaintAttachment(
            complaint_id=complaint_id,
            file_path=file_path,
            file_type=file.content_type,
            file_name=file.filename
        )
        db.add(db_attachment)
        db.commit()
        db.refresh(db_attachment)
        return db_attachment