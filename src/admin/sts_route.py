from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Query

from core.database import get_db
from core.dependencies import require_permissions, require_role
from core.permissions import Permissions
from core.exceptions import RessourceAlreadyExistsException, RessourceNotFoundException

from src.statistics.controllers import StatsController
from src.statistics.schemas import GlobalStatsOut, ReportSummaryOut



from src.organizations.schemas import OrganizationOut, OrganizationCreate, OrganizationUpdate, OrganizationCompetenceOut, OrganizationCompetenceCreate
from src.organizations.controllers import OrganizationController, CompetenceController

from src.complaints.controllers import ComplaintCategoryController, ComplaintController
from src.complaints.schemas import ComplaintOut, ComplaintStatus


router = APIRouter()

StatsCtrl = StatsController()



@router.get("/stats/dashboard", tags=["Admin Statistics"])
def get_dashboard_stats(db: Session = Depends(get_db),):
    """
    Récupère les statistiques en temps réel pour le Dashboard Admin.
    """
    return StatsCtrl.get_realtime_metrics(db)


@router.get("/stats/reports", response_model=List[ReportSummaryOut], tags=["Admin Statistics"])
def list_reports(db: Session = Depends(get_db)):
    """
    Liste les rapports statistiques mensuels enregistrés.
    """
    return StatsController.list_monthly_report(db)

@router.post("/stats/generate-report", tags=["Admin Statistics"])
def trigger_report_generation(db: Session = Depends(get_db)):
    """
    Force la génération d'un nouveau rapport statistique à l'instant T.
    """
    return StatsCtrl.generate_monthly_report(db)