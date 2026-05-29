
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, status

from core.database import get_db
from core.dependencies import require_permissions
from core.permissions import Permissions

from src.statistics.controllers import StatsController
from src.statistics.schemas import GlobalStatsOut


router = APIRouter()

StatsCtrl = StatsController()






@router.get("/dashboard", response_model=GlobalStatsOut, status_code=status.HTTP_200_OK)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Récupère les statistiques en temps réel pour le Dashboard Admin.
    """
    return StatsCtrl.get_realtime_metrics(db)
