from pydantic import BaseModel
from typing import List, Dict

class GlobalStatsOut(BaseModel):
    total_received_complaint: int
    resolution_rate: float
    average_resolution_time: float
    repartition_by_statut: dict
    repartition_canal: dict
    repartition_by_format: dict  # Nouveau champ
    pending_complaints: int
    completion_ratio: float = 0.0
    trends: dict
    top_categories: list = []
    generated_at: str

class ReportSummaryOut(BaseModel):
    id: int
    periode: str
    nombrePlaintesRecus: int
    tauxTraitementDelais: float
    delaisMoyenResolution: float

