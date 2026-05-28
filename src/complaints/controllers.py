import logging

from datetime import datetime
from typing import Optional, Any

from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import extract, func

from core.dependencies import get_user_permissions, check_users_existence
from core.permissions import Role, Permissions
from core.storage import save_upload_file
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException, UnprocessableActionException

from .models import Complaint, ComplaintStatus, ComplaintCategory, ComplaintAttachment, ComplaintTimeline, ComplaintFollowUp, AttachmentType
from src.organizations.controllers import OrganizationController
from .schemas import ComplaintCategoryCreate, ComplaintCategoryUpdate, TimelineCreate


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

        if not db_cat_complaint:
            raise RessourceNotFoundException

        # Check if there are any complaints using this category
        existing_complaints = db.query(Complaint).filter(Complaint.category_id == cat_complaint_id).first()

        if existing_complaints:
            raise UnprocessableActionException("Cannot delete category: there are complaints associated with this category")

        db.delete(db_cat_complaint)
        db.commit()
        return True














class ComplaintController:
    @staticmethod
    def generate_reference(db: Session):
        now = datetime.now()

        # On compte uniquement les plaintes de l'année en cours
        count = db.query(Complaint).filter(
            extract('year', Complaint.created_at) == now.year
        ).count()

        return f"CP-{now.year}-{now.month:02d}-{count + 1:04d}"

    @staticmethod
    def get_complaints_by_organization(
            db: Session,
            organization_id: int,
            status: Optional[ComplaintStatus] = None,
            skip: int = 0,
            limit: int = 100
    ):
        """
        Récupère les plaintes avec un JOIN pour éliminer le problème N+1 sur follow_up.
        """
        # On utilise .options(joinedload(...)) pour charger immédiatement la relation
        query = (
            db.query(Complaint)
            .options(joinedload(Complaint.follow_up))
            .filter(Complaint.organization_id == organization_id)
        )

        if status:
            query = query.filter(Complaint.status == status)

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_complaint_by_reference(db: Session, reference: str):
        # 1. Vérifier si la plainte existe et appartient à l'utilisateur (ou au staff)
        complaint = db.query(Complaint).filter(Complaint.reference == reference).first()
        if not complaint:
            raise RessourceNotFoundException("Complaint not found référence invalide.")

        """
        return {
        "reference": complaint.reference,
        "status": complaint.status,
        "created_at": complaint.created_at,
        "follow_up": complaint.follow_up,  # Contient les dates de séances et résolutions
        "documents": [doc for doc in complaint.attachments if doc.attachment_type != "INTERNAL"]
    }
        """

        return complaint

    @staticmethod
    def get_complaint_counts_by_status(db: Session, organization_id: int) -> dict:
        """
        Optionnel : Récupère les statistiques de plaintes par statut pour une organisation.
        """

        results = (
            db.query(Complaint.status, func.count(Complaint.id))
            .filter(Complaint.organization_id == organization_id)
            .group_by(Complaint.status)
            .all()
        )
        return {status.value: count for status, count in results}

    @staticmethod
    def get_complaints(db: Session):
        complaints = db.query(Complaint).all()
        return complaints

    @staticmethod
    def create_complaint(db: Session, data: Any, current_staff_user):

        staff_writer_id = None
        is_send_by_owner = True

        if current_staff_user is not None:
            staff_writer_id = current_staff_user.id
            is_send_by_owner = False

            # Bloquer explicitement si l'utilisateur est un admin
            if current_staff_user.role_code == Role.ADMIN.value:
                raise UnprocessableActionException("Administrators are not allowed to create complaints.")

        ref = ComplaintController.generate_reference(db)

        # --- ASSIGNATION AUTOMATIQUE ---
        org_id = OrganizationController.find_responsible_organization(
            db, data.location_id, data.category_id
        )

        # :TODO GERER LE CAS OU IL Y'A PAS D'ORGANISATION ATTRIBUÉ

        # 1. Initialiser l'objet de suivi (Follow-Up) avec ses valeurs par défaut
        #db_follow_up = ComplaintFollowUp(
            #description="Initialisation du suivi de la plainte."  # Requis car nullable=False
        #)

        # 2. Créer la plainte en y injectant le suivi via la relation
        db_complaint = Complaint(
            reference=ref,
            staff_writer_id=staff_writer_id,
            organization_id=org_id,
            is_send_by_owner=is_send_by_owner,
            #follow_up=db_follow_up,
            **data.model_dump(exclude={"country_code"})
        )

        db.add(db_complaint)
        db.commit()
        db.refresh(db_complaint)
        return db_complaint

    @staticmethod
    def update_complaint(db: Session, reference: str):
        complaint = ComplaintController.get_complaint_by_reference(db, reference)
        pass


    @staticmethod
    def _check_permission(db: Session, staff_members_id: list[str]):
        required_permissions = {Permissions.COMPLAINT_READ, Permissions.COMPLAINT_FOLLOW_UP}
        auth_users = []

        users = check_users_existence(db, staff_members_id)

        if not isinstance(users, list):
            users = [users] if users else []

        for user in users:
            user_permissions = set(get_user_permissions(user, db))

            # Utiliser issuperset (>=) pour vérifier que l'utilisateur a AU MOINS ces permissions
            if user_permissions.issuperset(required_permissions):
                auth_users.append(user)

        return auth_users


    @staticmethod
    def assign_complaint_to_staff_members(db: Session, complaint_id: int, current_staff_user, staff_members_id: list[str]):
        from src.users.models import Staff

        # find org
        # find complaint
        # verification complaint_org == org
        # verifier user has permission to followup
        # verifier user est dans le meme org que la plainte

        # 1. Trouver la plainte
        db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not db_complaint:
            raise RessourceNotFoundException

        # 2. Vérifier le profil de l'utilisateur actuel (CORRECTION ICI)
        # On récupère le profil de manière sécurisée
        current_profile = getattr(current_staff_user, 'staff_profile', None)
        logging.info("Current profile: {}".format(current_profile))

        if not current_profile:
            raise UnprocessableActionException("Your user account has no staff profile.")

        # 2. Vérifier que l'utilisateur actuel appartient à l'organisation de la plainte
        if db_complaint.organization_id != current_staff_user.staff_profile.organization_id:
            raise UnprocessableActionException(
                "You are not authorized, you belong to a different organization than the one assigned to the complaint."
            )

        logging.info("Complaint org id : {} \n current_staff org id {} ".format(db_complaint.organization_id, current_staff_user.staff_profile.organization_id))

        # 3. Vérifier les permissions et l'existence des membres cibles
        # Note : On filtre aussi pour s'assurer que les membres assignés sont dans la même organisation

        authorized_staff = ComplaintController._check_permission(db, staff_members_id)

        logging.info("authorized_staff: {}".format(authorized_staff))
        valid_staff_to_assign = []

        for s in authorized_staff:
            # On vérifie d'abord si le profil existe pour éviter le 'NoneType' error
            profile: Staff = getattr(s, 'staff_profile', None)

            if profile and profile.organization_id == db_complaint.organization_id:
                valid_staff_to_assign.append(s)

        logging.info("Valid staff_to_assign: {}".format(valid_staff_to_assign))

        if not valid_staff_to_assign:
            raise UnprocessableActionException("No valid staff member with a profile in your organization was found.")

        # 4. Assignation (Logique métier)
        # Exemple : mise à jour d'une table d'association ou d'un champ staff_id
        db_complaint.assigned_staff.extend(valid_staff_to_assign)

        #db_complaint.status = ComplaintStatus.RECEIVED

        db.commit()
        db.refresh(db_complaint)

        return db_complaint

    @staticmethod
    def unassign_complaint_from_staff_member(
            db: Session,
            complaint_id: int,
            current_staff_user,
            staff_member_id: str
    ):
        from src.users.models import Staff

        # 1. Trouver la plainte
        db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not db_complaint:
            raise RessourceNotFoundException("Complaint not found.")

        # 2. Vérifier le profil de l'utilisateur actuel
        current_profile = getattr(current_staff_user, 'staff_profile', None)
        logging.info("Current profile: {}".format(current_profile))

        if not current_profile:
            raise UnprocessableActionException("Your user account has no staff profile.")

        # 3. Vérifier que l'utilisateur actuel appartient à l'organisation de la plainte
        if db_complaint.organization_id != current_staff_user.staff_profile.organization_id:
            raise UnprocessableActionException(
                "You are not authorized, you belong to a different organization than the one assigned to the complaint."
            )

        # 4. Vérifier que le membre à retirer existe
        staff_to_remove = db.query(Staff).filter(Staff.id == staff_member_id).first()
        if not staff_to_remove:
            raise RessourceNotFoundException(f"Staff member with ID {staff_member_id} not found.")

        # 5. Vérifier que le membre est bien assigné à cette plainte
        if staff_to_remove not in db_complaint.assigned_staff:
            raise ValueError("This staff member is not assigned to this complaint.")

        # 6. Retirer le membre de la liste des assignés
        db_complaint.assigned_staff.remove(staff_to_remove)

        db.commit()
        db.refresh(db_complaint)

        logging.info(f"Staff member {staff_member_id} unassigned from complaint {complaint_id}")

        return db_complaint

    @staticmethod
    def get_unassigned_complaints(db: Session, skip: int = 0, limit: int = 100):
        """
        Récupère les plaintes sans organisation assignée, triées par les plus anciennes d'abord.
        """
        from src.complaints.models import Complaint

        unassigned_complaints = (
            db.query(Complaint)
            .filter(Complaint.organization_id.is_(None))
            .order_by(Complaint.created_at.asc())  # Plus anciennes d'abord
            .offset(skip)
            .limit(limit)
            .all()
        )

        return unassigned_complaints

    @staticmethod
    def manually_assign_organization(db: Session, complaint_id: int, organization_id: int, current_staff_user):
        """
        Assigne manuellement une organisation à une plainte.
        """
        from src.organizations.models import Organization

        # 1. Vérifier que la plainte existe
        db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not db_complaint:
            raise RessourceNotFoundException("Complaint not found.")

        # 2. Vérifier que la plainte n'a pas déjà une organisation
        if db_complaint.organization_id is not None:
            raise UnprocessableActionException(
                f"This complaint is already assigned to organization {db_complaint.organization_id}."
            )

        # 3. Vérifier les permissions de l'utilisateur courant
        if not current_staff_user:
            raise UnprocessableActionException("You must be logged in to perform this action.")

        # 4. Vérifier que l'organisation cible existe
        organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if not organization:
            raise RessourceNotFoundException(f"Organization with ID {organization_id} not found.")

        # 5. Assigner l'organisation
        db_complaint.organization_id = organization_id

        db.commit()
        db.refresh(db_complaint)

        return db_complaint

    @staticmethod
    def staff_member_assigned_complaints(
            db: Session,
            current_user,
            status: ComplaintStatus = None,
            page: int = 1,
            page_size: int = 10
    ):
        # 1. Vérifier si l'utilisateur est bien un staff
        if not current_user.staff_profile:
            raise UnprocessableActionException(
                "You are not authorized."
            )

        # 2. Construction de la requête de base
        query = db.query(Complaint).filter(
            Complaint.assigned_staff.any(id=current_user.id)
        )

        # 3. Ajout du filtre de statut si spécifié
        if status:
            query = query.filter(Complaint.status == status)

        # 4. Tri par date (le plus récent en premier), optionnel mais recommandé
        query = query.order_by(Complaint.created_at.desc())

        # 5. Calcul du décalage (offset)
        # Si page 1 : (1-1)*10 = 0 (on commence au début)
        # Si page 2 : (2-1)*10 = 10 (on saute les 10 premiers)
        offset = (page - 1) * page_size

        # 6. Application de la pagination
        complaints = query.offset(offset).limit(page_size).all()

        return complaints


    @staticmethod
    def close_complaint(db: Session, reference: str):
        complaint = ComplaintController.get_complaint_by_reference(db, reference)
        complaint.status = ComplaintStatus.CLOSED

        # ----- ajout ---------

        db.commit()
        db.refresh(complaint)
        return complaint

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






class AttachmentController:
    @staticmethod
    def add_attachment(db: Session, reference: str, file: UploadFile, doc_type: AttachmentType):

        complaint = ComplaintController.get_complaint_by_reference(db, reference)

        # Sécurité simple : seul l'auteur ou le staff à qui est attribuée la plainte peut ajouter des pièces jointes
        # todo : and current_user.role_code != "AGENT" verification de l'agent

        # if complaint.citizen_id != current_user.id :
            #raise HTTPException(status_code=403, detail="Not authorized")

        # 2. Vérifier le format (Optionnel)
        if not file.content_type.startswith("image/") and file.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="Only images and PDFs are allowed")

        file_path = save_upload_file(file)

        db_attachment = ComplaintAttachment(
            complaint_id=complaint.id,
            attachment_type=doc_type,
            file_path=file_path,
            file_type=file.content_type,
            file_name=file.filename,
            description="blablabla"
        )
        db.add(db_attachment)
        db.commit()
        db.refresh(db_attachment)
        return db_attachment





class FollowUpController:
    @staticmethod
    def update_follow_up(db: Session, complaint_id: int, data: dict, current_user):
        """
        Met à jour le dossier de suivi et synchronise le statut de la plainte.
        """
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not complaint:
            raise RessourceNotFoundException

        if current_user.id not in [staff.id for staff in complaint.assigned_staff]:
            raise UnprocessableActionException(
                "Access denied: you are not authorized as the assigned party to this complaint."
            )

        # todo: on ne follow-up pas un complaint avec status closed

        follow_up = db.query(ComplaintFollowUp).filter(ComplaintFollowUp.complaint_id == complaint.id).first()

        # Si le dossier de suivi n'existe pas encore pour cette plainte, on le crée
        if not follow_up:
            complaint.status = ComplaintStatus.RECEIVED
            follow_up = ComplaintFollowUp(complaint_id=complaint.id)
            db.add(follow_up)

        # Mise à jour dynamique des champs fournis
        for key, value in data.items():
            if hasattr(follow_up, key):
                setattr(follow_up, key, value)

        # --- Logique de synchronisation de statut ---
        if follow_up.closing_date:
            complaint.status = "RESOLVED"
        elif follow_up.conciliation_session_date or follow_up.is_additional_info_required:
            complaint.status = "IN_PROGRESS"
        elif follow_up.is_higher_assignment_required:
            complaint.status = "ESCALATED"

        try:
            db.commit()
            db.refresh(follow_up)
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Erreur lors de la sauvegarde {str(e)}")

        return follow_up