from sqlalchemy import Column, Integer, String, DateTime, Float, func

from core.database import Base





class Statistic(Base):
    """UML 'Statistic' Table"""
    __tablename__ = "statistics_reports"

    id = Column(Integer, primary_key=True, index=True)
    # Report period
    period = Column(String)  # e.g., "May 2026"

    # UML Indicators
    received_complaints = Column(Integer, default=0)    # Total plainte
    sla_compliance_rate = Column(Float, default=0.0)  # taux de traitement délais % meeting the SLA
    average_resolution_time = Column(Float, default=0.0)  # Délais moyen de résolution in days
    format = Column(String)  # Analytics by format (Digital vs Paper)

    # Management additions
    satisfaction_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default=func.now())

