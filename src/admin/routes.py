from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.dependencies import require_permissions, require_role
from core.permissions import Permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

#from src.users.controllers import UserController, RoleController

from src.auth.controllers import AuthController



from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate, OrganizationCompetenceOut, OrganizationCompetenceCreate
from src.organizations.controllers import OrganizationController, CompetenceController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintOut, ComplaintStatus

router = APIRouter()


AuthCtrl = AuthController()
ComplaintCCtrl = ComplaintCategoryController()




@router.post("/organizations/competences", response_model=OrganizationCompetenceOut, tags=["Admin Organizations Competences"])
def create_competence_rule(
    data: OrganizationCompetenceCreate,
    db: Session = Depends(get_db)
):
    """
    Définit quelle organisation gère quel type de plainte dans quelle zone.
    """
    return CompetenceController.assign_competence(db, data)


@router.get("/organizations/competences", response_model=List[OrganizationCompetenceOut], tags=["Admin Organizations Competences"])
def list_competence_rules(db: Session = Depends(get_db)):
    return CompetenceController.get_all_competences(db)


@router.delete("/organizations/competences/{competence_id}", status_code=204, tags=["Admin Organizations Competences"])
def remove_competence_rule(
    competence_id: int,
    db: Session = Depends(get_db)
):
    if not CompetenceController.delete_competence(db, competence_id):
        raise HTTPException(status_code=404, detail="Règle de compétence non trouvée")
    return None













