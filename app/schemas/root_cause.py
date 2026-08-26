from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class RootCauseRequest(BaseModel):
    dataset_id: str
    anomaly_id: Optional[str] = None
    metric_name: str
    timestamp: datetime
    site: Optional[str] = None
    department: Optional[str] = None


class RootCauseResponse(BaseModel):
    id: str
    analysis_run_id: str
    dataset_id: str
    anomaly_id: Optional[str] = None
    primary_anomaly: str
    evidence: Optional[Dict[str, Any]] = None
    ai_summary: Optional[str] = None
    potential_causes: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    confidence: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class EvidenceItem(BaseModel):
    metric: str
    change_percent: float
    previous_value: Optional[float] = None
    current_value: Optional[float] = None
