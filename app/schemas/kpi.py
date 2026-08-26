from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class KPIRequest(BaseModel):
    dataset_id: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    site: Optional[str] = None
    department: Optional[str] = None
    metrics: Optional[list[str]] = None


class KPIResponse(BaseModel):
    id: str
    analysis_run_id: str
    dataset_id: str
    metric_name: str
    metric_value: Optional[float] = None
    site: Optional[str] = None
    department: Optional[str] = None
    timestamp: datetime
    additional_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class KPISummaryResponse(BaseModel):
    dataset_id: str
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    kpis: Dict[str, Any]
    total_records: int
