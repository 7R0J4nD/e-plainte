
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from core.database import get_db
from src.auth.controllers import AuthController # Ton helper JWT
from src.complaints.controllers import ComplaintController, MediaController
from src.complaints.schemas import ComplaintAuthCreate, ComplaintOut, TimelineCreate, TimelineOut, ComplaintAnonymousCreate

router = APIRouter()

AuthCtrl = AuthController()
ComplaintCtrl = ComplaintController()







@router.post("/public", response_model=ComplaintOut)
def create_public_complaint(
    data: ComplaintAnonymousCreate,
    db: Session = Depends(get_db)
):
    """Dépot libre sans compte utilisateur."""
    return ComplaintController.create_complaint(db, data, citizen_id=None)


# --- ROUTE 2 : CONNECTÉ (Sécurisée) ---
@router.post("/me", response_model=ComplaintOut)
def create_auth_complaint(
    data: ComplaintAuthCreate,
    db: Session = Depends(get_db),
    current_user = Depends(AuthCtrl.get_current_user)
):
    """Dépot via un compte citoyen (données pré-remplies)."""
    # On injecte les infos de l'utilisateur connecté
    return ComplaintCtrl.create_complaint(
        db,
        data,
        citizen_id=current_user.id,
        full_name=f"{current_user.first_name} {current_user.last_name}",
        email=current_user.email
    )


@router.post("/{complaint_id}/attachments", tags=["Complaints"])
async def upload_complaint_attachment(
        complaint_id: int,
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user = Depends(AuthCtrl.get_current_user),
):
    # 1. Vérifier si la plainte existe et appartient à l'utilisateur (ou au staff)
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    # Sécurité simple : Seul l'auteur ou le staff peut ajouter des pièces jointes
    if complaint.citizen_id != current_user.id and current_user.role_code != "AGENT":
        raise HTTPException(status_code=403, detail="Not authorized")

    # 2. Vérifier le format (Optionnel)
    if not file.content_type.startswith("image/") and file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only images and PDFs are allowed")

    return MediaController.add_attachment(db, complaint_id, file)


@router.post("/{complaint_id}/timeline", response_model=TimelineOut)
def add_complaint_update(
        complaint_id: int,
        data: TimelineCreate,
        db: Session = Depends(get_db),
        current_user=Depends(AuthCtrl.get_current_user),
):
    """
    Ajouter un commentaire ou changer le statut d'une plainte.
    """
    # Vérification des permissions :
    # Un citoyen ne peut pas mettre de message 'is_internal=True'
    if current_user.role_code != "AGENT" and data.is_internal:
        raise HTTPException(status_code=403, detail="Seul le staff peut poster des messages internes.")

    entry = ComplaintController.add_timeline_entry(db, complaint_id, current_user.id, data)
    if not entry:
        raise HTTPException(status_code=404, detail="Plainte non trouvée.")

    # Transformation simple pour le schéma de sortie
    entry.author_name = f"{current_user.first_name} {current_user.last_name}"
    return entry

