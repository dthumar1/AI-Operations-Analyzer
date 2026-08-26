from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class ReportCreate(BaseModel):
    dataset_id: str
    name: str
    report_type: str = Field(..., description="Report type: summary, detailed, executive")
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None
    filters: Optional[Dict[str, Any]] = None


class ReportResponse(BaseModel):
    id: str
    dataset_id: str
    name: str
    report_type: str
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None
    filters: Optional[Dict[str, Any]] = None
    kpi_summary: Optional[Dict[str, Any]] = None
    best_metrics: Optional[Dict[str, Any]] = None
    worst_metrics: Optional[Dict[str, Any]] = None
    anomalies: Optional[List[Dict[str, Any]]] = None
    root_cause_analysis: Optional[Dict[str, Any]] = None
    recommendations: Optional[List[str]] = None
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
