import phonenumbers

from sqlalchemy import Column, String, ForeignKey, Integer, Text, DateTime, Enum, func, Boolean
from sqlalchemy.orm import relationship, validates
import enum
from core.database import Base







class ComplainantSex(str, enum.Enum):
    FEMALE = "FEMALE"
    MALE = "MALE"
    OTHER = "OTHER"


class ComplainantAge(str, enum.Enum):
    LESS_THAN = "LESS_THAN_35"
    MORE_THAN = "MORE_THAN_35"


class AttachmentType(str, enum.Enum):
    PREUVE = "PREUVE"   # TODO :
    PV_SEANCE = "PV_SEANCE" # TODO:
    REPORT = "REPORT"
    AUTRE = "AUTRE"


class ComplaintStatus(str, enum.Enum):
    PENDING = "PENDING"  # Reçue, non traitée
    RECEIVED = "RECEIVED"  # En cours d'analyse
    IN_PROGRESS = "IN_PROGRESS"  # En cours de résolution
    RESOLVED = "RESOLVED"  # Résolue
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"  # Rejetée/Invalide


class ComplainantType(str, enum.Enum):
    HUMAN = "HUMAN"  # Reçue, non traitée
    ORGANIZATION = "ORGANIZATION"  # En cours d'analyse
    ANONYMOUS = "ANONYMOUS"


class CanalType(str, enum.Enum):
    WEB = "WEB"  # Reçue, non traitée


class FormatType(str, enum.Enum):
    DIGITAL = "DIGITAL"  # Reçue, non traitée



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



class ComplaintAttachment(Base):
    __tablename__ = "complaint_attachments"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False)

    # Type de document pour savoir où l'afficher dans l'interface
    attachment_type = Column(Enum(AttachmentType), nullable=False, default=AttachmentType.PREUVE)

    file_path = Column(String, nullable=False)  # Chemin vers le fichier
    file_type = Column(String, nullable=False)  # ex: image/jpeg, application/pdf
    file_name = Column(String, nullable=False)  # Nom d'origine
    file_size = Column(Integer, nullable=True)  # Taille en octets

    created_at = Column(DateTime, server_default=func.now())

    complaint = relationship("Complaint", back_populates="attachments")


# N'oublie pas d'ajouter la relation dans la classe Complaint :
# attachments = relationship("ComplaintAttachment", back_populates="complaint", cascade="all, delete-orphan")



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
    complainant_type = Column(Enum(ComplainantType), default=ComplainantType.ANONYMOUS)

    # todo :
    is_send_by_owner = Column(Boolean, default=True, nullable=False)
    # Si la plainte est envoyé par un membre du staff
    staff_writer_id = Column(String, ForeignKey("users.id"))

    canal = Column(Enum(CanalType), default=CanalType.WEB)
    format = Column(Enum(FormatType), default=FormatType.DIGITAL)

    # Statut et Priorité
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
    # todo:
    staff = relationship("User", foreign_keys=[staff_writer_id])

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
            # On tente de parser le numéro (le '+' doit être présent si envoyé par l'API)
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





class ComplaintFollowUp(Base):
    __tablename__ = "complaint_follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), unique=True)

    # --- Phase d'Instruction ---
    date_demande_info = Column(DateTime, nullable=True)
    date_reception_info = Column(DateTime, nullable=True)
    info_complementaire_requise = Column(Text, nullable=True)

    # --- Phase de Conciliation (Niveau 1) ---
    date_seance_conciliation = Column(DateTime, nullable=True)
    lieu_seance = Column(String, nullable=True)
    # pv_seance est retiré -> sera un Attachment de type PV_SEANCE
    resolution_trouvee = Column(Text, nullable=True)

    # --- Phase d'Escalade (Niveau 2) ---
    assignation_niveau_superieur = Column(String, nullable=True)
    date_seance2 = Column(DateTime, nullable=True)
    lieu_seance2 = Column(String, nullable=True)
    resolution_niveau_superieur = Column(Text, nullable=True)

    # --- Clôture & Satisfaction ---
    synthese_resolution = Column(Text, nullable=True)
    satisfaction_plaignant = Column(String, nullable=True)
    date_cloture = Column(DateTime, nullable=True)
    delais_resolution = Column(String, nullable=True)
    observations_finales = Column(Text, nullable=True)

    complaint = relationship("Complaint", back_populates="follow_up")



