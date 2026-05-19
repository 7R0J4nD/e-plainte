import phonenumbers

from sqlalchemy import Column, String, ForeignKey, Integer, Text, DateTime, Enum, func, Boolean, Interval, Table
from sqlalchemy.orm import relationship, validates
import enum
from core.database import Base






"""
    COMPLAINTS ENUM ATTRIBUTES
"""
class ComplainantSex(str, enum.Enum):
    FEMALE = "FEMALE"
    MALE = "MALE"
    OTHER = "OTHER"


class ComplainantAge(str, enum.Enum):
    LESS_THAN = "LESS_THAN_35"
    MORE_THAN = "MORE_THAN_35"


class AttachmentType(str, enum.Enum):
    COMPLAINT = "COMPLAINT"
    EVIDENCE = "EVIDENCE"
    SESSION_REPORT = "SESSION_REPORT"
    OTHER = "OTHER"


class ComplaintStatus(str, enum.Enum):
    PENDING = "PENDING"  # Reçue, non traitée
    RECEIVED = "RECEIVED"  # En cours d'analyse
    IN_PROGRESS = "IN_PROGRESS"  # En cours de résolution
    ESCALATED = "ESCALATED" # Niveau supérieur
    RESOLVED = "RESOLVED"  # Résolue
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"  # Rejetée/Invalide


class ComplainantType(str, enum.Enum):
    HUMAN = "HUMAN"
    ORGANIZATION = "ORGANIZATION"
    ANONYMOUS = "ANONYMOUS"


class CanalType(str, enum.Enum):
    WEB = "WEB"
    CALL = "CALL"


class FormatType(str, enum.Enum):
    TEXT = "TEXT"
    AUDIO = "AUDIO"





complaint_staff_pivot = Table(
    "complaint_staff",
    Base.metadata,
    Column("complaint_id", ForeignKey("complaints.id")),
    Column("user_id", ForeignKey("users.id"))
)






"""
    COMPLAINT TIMELINE MODEL
"""
class ComplaintTimeline(Base):
    __tablename__ = "complaint_timeline"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)  # L'auteur de l'action

    # Type d'événement : 'COMMENT', 'STATUS_CHANGE', 'ASSIGNMENT'
    event_type = Column(String, nullable=False, default="COMMENT")

    # Le message ou la description de l'action
    content = Column(Text, nullable=False)

    # Pour les changements de statut : stocker l'ancien et le nouveau
    old_status = Column(String, nullable=True)
    new_status = Column(String, nullable=True)

    # Visibilité : certains commentaires sont internes (Staff uniquement)
    is_internal = Column(Boolean, default=False)

    created_at = Column(DateTime, server_default=func.now())

    # Relations
    complaint = relationship("Complaint", back_populates="timeline")
    author = relationship("User")



"""
    COMPLAINT ATTACHEMENT MODEL
"""
class ComplaintAttachment(Base):
    __tablename__ = "complaint_attachments"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)

    # Type de document pour savoir où l'afficher dans l'interface
    attachment_type = Column(Enum(AttachmentType), nullable=False, default=AttachmentType.EVIDENCE)

    file_path = Column(String, nullable=False)  # Chemin vers le fichier
    file_type = Column(String, nullable=False)  # ex: image/jpeg, application/pdf
    file_name = Column(String, nullable=False)  # Nom d'origine
    file_size = Column(Integer, nullable=True)  # Taille en octets

    created_at = Column(DateTime, server_default=func.now())

    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)

    complaint = relationship("Complaint", back_populates="attachments")


# N'oublie pas d'ajouter la relation dans la classe Complaint :
# attachments = relationship("ComplaintAttachment", back_populates="complaint", cascade="all, delete-orphan")



"""
    COMPLAINT CATEGORY MODEL
"""
class ComplaintCategory(Base):
    __tablename__ = "complaint_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    score = Column(Integer, nullable=False)

    competences = relationship(
        "OrganizationCompetence",
        back_populates="category"
    )

    #subcategories = relationship("ComplaintSubCategory", back_populates="category", cascade="all, delete-orphan")

    @validates('name')
    def validate_name(self, key, value):
        if value:
            value = value.lower()

        return value


"""class ComplaintSubCategory(Base):
    __tablename__ = "complaint_subcategories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category_id = Column(Integer, ForeignKey("complaint_categories.id"))

    category = relationship("ComplaintCategory", back_populates="subcategories")
    complaints = relationship("Complaint", back_populates="subcategory")"""



"""
    COMPLAINT MODEL
"""
class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    reference = Column(String, unique=True, index=True)  # ex: CP-2024-001
    complaint_reason = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    is_anonymous = Column(Boolean, default=False, nullable=False)

    complainant_first_name = Column(String(50), nullable=True)
    complainant_last_name = Column(String(30), nullable=True)
    complainant_email = Column(String(50), nullable=True)
    complainant_phone_number = Column(String(20), nullable=True)

    complainant_sex = Column(Enum(ComplainantSex), nullable=True)
    complainant_age = Column(Enum(ComplainantAge), nullable=True)
    complainant_type = Column(Enum(ComplainantType), default=ComplainantType.ANONYMOUS.value)

    # todo : c'est ok ! Si tester ? à enlever
    is_send_by_owner = Column(Boolean, default=True, nullable=False)
    # Si la plainte est envoyé par un membre du staff
    staff_writer_id = Column(String, ForeignKey("users.id"))

    canal = Column(Enum(CanalType), default=CanalType.WEB)
    format = Column(Enum(FormatType), default=FormatType.TEXT)

    # Status and Priority
    status = Column(Enum(ComplaintStatus), default=ComplaintStatus.PENDING)
    priority = Column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH, URGENT

    # Liaisons Géo
    # Où ? (Pointe vers le niveau le plus bas de l'arbre Location choisi par l'user)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    # Quoi ? (Classification)
    category_id = Column(Integer, ForeignKey("complaint_categories.id"), nullable=False)

    # Qui traite ? (Assignation automatique ou manuelle)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)

    # Dates
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relations
    staff = relationship("User", foreign_keys=[staff_writer_id])

    # Là, assigned_staff devient une liste, et .any() fonctionnera !
    assigned_staff = relationship("User", secondary=complaint_staff_pivot)

    location = relationship("Location", back_populates="complaints")
    category = relationship("ComplaintCategory")
    organization = relationship("Organization")
    follow_up = relationship("ComplaintFollowUp", back_populates="complaint", uselist=False)
    timeline = relationship("ComplaintTimeline", back_populates="complaint", cascade="all, delete-orphan")

    # Pour le futur : Photos/Pièces jointes
    attachments = relationship("ComplaintAttachment", back_populates="complaint", cascade="all, delete-orphan")

    @validates('complainant_last_name')
    def force_upper(self, key, value):
        return value.upper() if value else None

    # 2. Formatage automatique du téléphone
    @validates('complainant_phone_number')
    def validate_phone(self, key, value):
        if not value:
            return None

        try:
            # On tente de parser le numéro (le '+' doit être présent si envoyé par l'API.)
            parsed_number = phonenumbers.parse(value, None)
            if not phonenumbers.is_valid_number(parsed_number):
                raise ValueError("Numéro de téléphone invalide")

            # On stocke toujours au format international strict (+22890...)
            return phonenumbers.format_number(
                parsed_number,
                phonenumbers.PhoneNumberFormat.E164
            )
        except Exception:
            # Si le format est illisible, on lève une erreur
            raise ValueError(f"Le format du numéro '{value}' est incorrect.")



"""
    COMPLAINT FOLLOW UP MODEL
"""
class ComplaintFollowUp(Base):
    __tablename__ = "complaint_follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)

    opening_date = Column(DateTime, nullable=True)
    is_additional_info_required = Column(Boolean, default=False)

    # --- Phase d'Instruction ---
    additional_info_request_date = Column(DateTime, nullable=True)
    additional_info_reception_date = Column(DateTime, nullable=True)

    # --- Phase de Conciliation (Niveau 1) ---
    conciliation_session_date = Column(DateTime, nullable=True)
    session_location = Column(String, nullable=True)
    session_result = Column(Text, nullable=True)

    # --- Phase d'Escalade (Niveau 2) ---
    is_higher_assignment_required = Column(Boolean, default=False)
    higher_conciliation_session_date = Column(DateTime, nullable=True)
    higher_session_location = Column(String, nullable=True)
    higher_session_result = Column(Text, nullable=True)

    # --- Clôture & Satisfaction ---
    synthesis_result = Column(Text, nullable=True)
    is_complainant_satisfied = Column(Boolean, default=False)
    closing_date = Column(DateTime, nullable=True)
    resolution_time = Column(Interval, nullable=True)
    final_observation = Column(Text, nullable=True)

    is_complaint_closed_by_complainant = Column(Boolean, default=False)

    complaint_id = Column(Integer, ForeignKey("complaints.id"), unique=True)
    complaint = relationship("Complaint", back_populates="follow_up")



