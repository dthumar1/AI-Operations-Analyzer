from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class OperationalRecordCreate(BaseModel):
    timestamp: datetime
    site: str = Field(..., description="Site identifier")
    department: str = Field(..., description="Department name")
    processed_units: Optional[float] = None
    planned_units: Optional[float] = None
    labor_hours: Optional[float] = None
    errors: Optional[int] = None
    sla_target: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class OperationalRecordResponse(BaseModel):
    id: str
    dataset_id: str
    timestamp: datetime
    site: str
    department: str
    processed_units: Optional[float] = None
    planned_units: Optional[float] = None
    labor_hours: Optional[float] = None
    errors: Optional[int] = None
    sla_target: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
