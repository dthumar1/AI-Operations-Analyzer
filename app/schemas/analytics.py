from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class TrendRequest(BaseModel):
    dataset_id: str
    metric: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    site: Optional[str] = None
    department: Optional[str] = None
    interval: str = "daily"  # daily, weekly, monthly


class TrendResponse(BaseModel):
    metric: str
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    interval: str
    data_points: List[Dict[str, Any]]
    trend_direction: str  # increasing, decreasing, stable
    percent_change: Optional[float] = None
    moving_average: Optional[List[float]] = None


class AISummaryRequest(BaseModel):
    dataset_id: str
    analysis_type: str  # kpi, anomaly, root_cause, comprehensive
    context: Optional[Dict[str, Any]] = None


class AISummaryResponse(BaseModel):
    summary: str
    key_findings: List[str]
    recommendations: List[str]
    confidence: str
    data_context: Optional[Dict[str, Any]] = None
