from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.dependencies import require_permissions, require_role
from core.permissions import Permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

#from src.users.controllers import UserController, RoleController

from src.auth.controllers import AuthController



from src.organizations.schemas import OrganizationUpdate, OrganizationCompetenceOut, OrganizationCompetenceCreate
from src.organizations.controllers import OrganizationController, CompetenceController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintOut, ComplaintStatus

router = APIRouter()


AuthCtrl = AuthController()
ComplaintCCtrl = ComplaintCategoryController()




@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=OrganizationCompetenceOut,
    dependencies=[Depends(require_permissions([Permissions.COMPETENCE_ORG_MANAGE, Permissions.COMPETENCE_ORG_CREATE]))]
)
def create_competence_rule(
    data: OrganizationCompetenceCreate,
    db: Session = Depends(get_db)
):
    """
    Définit quelle organisation gère quel type de plainte dans quelle zone.
    """
    try:
        return CompetenceController.assign_competence(db, data)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create competence rule ! {str(e)}"
        ) from e


@router.get(
"", response_model=List[OrganizationCompetenceOut], status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_permissions([Permissions.COMPETENCE_ORG_MANAGE, Permissions.COMPETENCE_ORG_READ]))]
)
def list_competence_rules(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Nombre d'éléments à sauter"),
    limit: int = Query(10, ge=1, le=100, description="Nombre maximum d'éléments à retourner"),
    search: Optional[str] = Query(None, description="Mot-clé pour filtrer par label, organisation ou catégorie")
):
    try:
        return CompetenceController.get_all_competences(
            db=db,
            skip=skip,
            limit=limit,
            search=search
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve competence rule ! {str(e)}"
        ) from e


@router.delete(
"/{competence_id}", status_code=204,
    dependencies=[Depends(require_permissions([Permissions.COMPETENCE_ORG_MANAGE, Permissions.COMPETENCE_ORG_DELETE]))]
)
def remove_competence_rule(
    competence_id: int,
    db: Session = Depends(get_db)
):
    if not CompetenceController.delete_competence(db, competence_id):
        raise HTTPException(status_code=404, detail="Règle de compétence non trouvée")
    return None













