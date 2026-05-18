from sqlalchemy import func
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from src.complaints.models import Complaint, ComplaintFollowUp
from src.organizations.models import Organization
from .models import Statistic


class StatsController:
    @staticmethod
    def generate_monthly_report(db: Session, organization_id: int = None):
        # 1. Nombre total de plaintes
        total = db.query(Complaint).count()

        # 2. Délai moyen de résolution (Basé sur SuiviPlainte.delaisResolution)
        # On calcule la moyenne des jours réels de résolution
        avg_days = db.query(func.avg(ComplaintFollowUp.resolution_time)).filter(
            ComplaintFollowUp.closing_date is not None
        ).scalar() or 0

        # 3. Taux de traitement dans les délais (SLA)
        # Comparaison entre "délais Resolution" et le "délais Traitement" de l'Organe
        on_time = db.query(ComplaintFollowUp).join(Complaint).join(Organization).filter(
            ComplaintFollowUp.resolution_time <= Organization.resolution_time
        ).count()

        taux_sla = (on_time / total * 100) if total > 0 else 0

        # Enregistrement du rapport
        report = Statistic(
            period=datetime.now().strftime("%B %Y"),
            received_complaints=total,
            sla_compliance_rate=taux_sla,
            average_resolution_time=avg_days
        )
        db.add(report)
        db.commit()
        return report

