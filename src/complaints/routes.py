from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from core.database import get_db
from src.auth.controllers import AuthController
from src.complaints.controllers import ComplaintController, AttachmentController, FollowUpController, ComplaintCategoryController
from src.complaints.schemas import ComplaintOut, ComplaintInput, TimelineCreate, TimelineOut, ComplaintAnonymousCreate, FollowUpUpdate, ComplaintCategoryOut
from src.complaints.models import AttachmentType
from utilities.exceptions import RessourceNotFoundException

router = APIRouter()

AuthCtrl = AuthController()
ComplaintCtrl = ComplaintController()
ComplaintCCtrl = ComplaintCategoryController()






@router.get("/categories", response_model=List[ComplaintCategoryOut], tags=["Complaints Categories"])
def list_complaint_categories(db: Session = Depends(get_db)):
    """Récupérer la liste de tous les categories de plainte."""
    try:
        return ComplaintCCtrl.get_all_complaints_category(db=db)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint categories ! {str(e)}") from e


@router.get("/categories/{complaint_cat_id}", response_model=ComplaintCategoryOut, tags=["Complaints Categories"])
def get_complaint_category(complaint_cat_id: int, db: Session = Depends(get_db)):
    """Récupérer la liste de tous les organes de gestion."""
    try:
        return ComplaintCCtrl.get_complaints_category(db=db, complaint_cat_id=complaint_cat_id)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to retrieve complaint category ! {str(e)}") from e


@router.post("/public", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED, description="")
def create_public_complaint(
    data: ComplaintInput,
    db: Session = Depends(get_db)
):
    """Dépot libre sans compte utilisateur."""
    try:
        return ComplaintController.create_complaint(db, data, staff_writer_id=None)

    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve)) from ve

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to create complaint ! {str(e)}") from e


"""# --- ROUTE 2 : CONNECTÉ (Sécurisée) ---
@router.post("/me", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED, description="")
def create_auth_complaint(
    data: ComplaintAuthCreate,
    db: Session = Depends(get_db),
    current_user = Depends(AuthCtrl.get_current_user)
):
    #Dépot via un compte citoyen (données pré-remplies).
    # On injecte les infos de l'utilisateur connecté
    return ComplaintCtrl.create_complaint(
        db,
        data,
        citizen_id=current_user.id
    )"""


@router.get("/track/{reference}", response_model=ComplaintOut, status_code=status.HTTP_200_OK)
def track_complaint_public(
        reference: str,
        db: Session = Depends(get_db)
):
    """
    Permet à un citoyen de voir l'état de sa plainte via la référence.
    """
    try:
        return ComplaintCtrl.get_complaint_by_reference(db, reference)

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf))
    except Exception as ex:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(ex))


@router.post("/{reference}/closed", response_model=ComplaintOut, status_code=status.HTTP_200_OK)
def close_complaint_by_citizen(
        reference: str,
        db: Session = Depends(get_db)
):
    """
    Permet à un citoyen de cloturer sa plainte via la référence.
    """
    try:
        return ComplaintCtrl.closed_complaint(db, reference)

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf))
    except Exception as ex:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(ex))


@router.patch("/{reference}/follow-up", response_model=FollowUpUpdate)
def update_complaint_status_and_followup(
    reference: str,
    data: FollowUpUpdate,
    db: Session = Depends(get_db),
    #current_user = Depends(AuthCtrl.get_current_user) # todo : Seul le staff adéquat gère le suivi
):
    """
    Permet à l'agent de remplir le dossier de suivi (conciliation, PV, clôture).
    """
    update_data = data.model_dump(exclude_unset=True)
    return FollowUpController.update_follow_up(db, reference, update_data)



@router.post("/{reference}/attachments")
async def upload_complaint_attachment(
        reference: str,
        attachment_type: AttachmentType, # L'agent choisit PV_SEANCE, RAPPORT, etc.
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user = Depends(AuthCtrl.get_current_user),
):
    # todo : seul les agents affectés à la plainte ont le droit d'ajouter des rapports
    try:
        return AttachmentController.add_attachment(db, reference, file, attachment_type)

    except RessourceNotFoundException as rnf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(rnf)) from rnf

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to attach file to complaint ! {str(e)}"
        )from e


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

