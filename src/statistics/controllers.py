
from sqlalchemy import func
from datetime import datetime, timedelta
from sqlalchemy import func, case
from sqlalchemy.orm import Session


from src.complaints.models import Complaint, ComplaintFollowUp, ComplaintCategory
from src.organizations.models import Organization
from .models import Statistic


class StatsController_old:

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

    @staticmethod
    def list_monthly_report(db: Session):
        return db.query(Statistic).order_by(Statistic.created_at.desc()).all()




class StatsController:

    @staticmethod
    def list_monthly_report(db: Session):
        return db.query(Statistic).order_by(Statistic.created_at.desc()).all()

    @staticmethod
    def get_realtime_metrics(db: Session):
        """
        Calcule les indicateurs clés en temps réel pour le Dashboard Admin.
        """
        from datetime import datetime, timedelta
        from sqlalchemy import func

        now = datetime.now()
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)

        # 1. Nombre total de plaintes
        total_received_complaint = db.query(Complaint).count()

        # 2. Taux de résolution (%)
        complaints_resolved = db.query(Complaint).filter(Complaint.status == "RESOLVED").count()
        resolution_rate = (
                    complaints_resolved / total_received_complaint * 100) if total_received_complaint > 0 else 0.0

        # 3. Délai moyen de résolution
        avg_result = db.query(func.avg(ComplaintFollowUp.resolution_time)).filter(
            ComplaintFollowUp.closing_date != None
        ).scalar() or 0.0

        if hasattr(avg_result, 'total_seconds'):
            average_resolution_time = avg_result.total_seconds() / 86400
        else:
            average_resolution_time = float(avg_result) if avg_result else 0.0

        # 4. Répartition par Statut
        status_counts = db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
        repartition_by_statut = {}
        for status, count in status_counts:
            if hasattr(status, 'value'):
                status = status.value
            repartition_by_statut[status] = count

        # 5. Répartition par Canal
        canal_counts = db.query(Complaint.canal, func.count(Complaint.id)).group_by(Complaint.canal).all()
        repartition_canal = {}
        for canal, count in canal_counts:
            if hasattr(canal, 'value'):
                canal = canal.value
            repartition_canal[canal] = count

        # 6. Répartition par Format (nouveau)
        format_counts = db.query(Complaint.format, func.count(Complaint.id)).group_by(Complaint.format).all()
        repartition_by_format = {}
        for format_type, count in format_counts:
            if hasattr(format_type, 'value'):
                format_type = format_type.value
            repartition_by_format[format_type] = count

        # 7. Plaintes en cours
        pending_complaints = db.query(Complaint).filter(Complaint.status != "RESOLVED").count()

        # 8. Ratio de complétion
        completion_ratio = (complaints_resolved / pending_complaints) if pending_complaints > 0 else 0.0

        # 9. Tendances
        recent_trend = db.query(Complaint).filter(Complaint.created_at >= seven_days_ago).count()
        monthly_trend = db.query(Complaint).filter(Complaint.created_at >= thirty_days_ago).count()
        percentage_change = ((recent_trend - monthly_trend) / monthly_trend * 100) if monthly_trend > 0 else 0.0

        trends = {
            "last_7_days": recent_trend,
            "last_30_days": monthly_trend,
            "percentage_change_30d": round(percentage_change, 2)
        }

        # 10. Top catégories
        top_categories = []
        categories = db.query(
            ComplaintCategory.name,
            func.count(Complaint.id)
        ).join(
            Complaint, Complaint.category_id == ComplaintCategory.id
        ).group_by(
            ComplaintCategory.name
        ).order_by(
            func.count(Complaint.id).desc()
        ).limit(3).all()

        for cat_name, count in categories:
            top_categories.append({
                "category": cat_name,
                "count": count
            })

        return {
            "total_received_complaint": total_received_complaint,
            "resolution_rate": round(resolution_rate, 2),
            "average_resolution_time": round(average_resolution_time, 1),
            "repartition_by_statut": repartition_by_statut,
            "repartition_canal": repartition_canal,
            "repartition_by_format": repartition_by_format,  # Nouveau champ
            "pending_complaints": pending_complaints,
            "completion_ratio": round(completion_ratio, 2),
            "trends": trends,
            "top_categories": top_categories,
            "generated_at": now.isoformat()
        }


    @staticmethod
    def generate_monthly_report(db: Session, organization_id: int = None):
        from datetime import datetime

        # Base query
        query = db.query(Complaint)
        if organization_id:
            query = query.filter(Complaint.organization_id == organization_id)
        total = query.count()

        # Délai moyen de résolution
        resolution_query = db.query(func.avg(ComplaintFollowUp.resolution_time)).filter(
            ComplaintFollowUp.closing_date.isnot(None)  # ← Alternative avec isnot()
        )

        if organization_id:
            resolution_query = resolution_query.join(Complaint).filter(Complaint.organization_id == organization_id)

        avg_result = resolution_query.scalar() or 0

        if hasattr(avg_result, 'total_seconds'):
            avg_days = round(avg_result.total_seconds() / 86400, 1)
        else:
            avg_days = round(float(avg_result), 1) if avg_result else 0

        # SLA
        sla_query = db.query(ComplaintFollowUp).join(Complaint).join(Organization).filter(
            ComplaintFollowUp.closing_date.isnot(None),
            ComplaintFollowUp.resolution_time <= Organization.resolution_time
        )

        if organization_id:
            sla_query = sla_query.filter(Complaint.organization_id == organization_id)

        on_time = sla_query.count()
        taux_sla = round((on_time / total * 100), 2) if total > 0 else 0

        report = Statistic(
            period=datetime.now().strftime("%B %Y"),
            received_complaints=total,
            sla_compliance_rate=taux_sla,
            average_resolution_time=avg_days
        )
        db.add(report)
        db.commit()
        db.refresh(report)

        return report