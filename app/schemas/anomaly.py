from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class AnomalyRequest(BaseModel):
    dataset_id: str
    metric_name: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    site: Optional[str] = None
    department: Optional[str] = None
    detection_method: Optional[str] = "zscore"  # zscore, iqr, isolation_forest


class AnomalyResponse(BaseModel):
    id: str
    analysis_run_id: str
    dataset_id: str
    metric_name: str
    timestamp: datetime
    expected_value: Optional[float] = None
    actual_value: Optional[float] = None
    deviation_percent: Optional[float] = None
    severity: str
    detection_method: str
    site: Optional[str] = None
    department: Optional[str] = None
    context_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnomalySummaryResponse(BaseModel):
    dataset_id: str
    metric_name: str
    total_anomalies: int
    severity_breakdown: Dict[str, int]
    anomalies: list[AnomalyResponse]
