from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class DatasetCreate(BaseModel):
    name: str = Field(..., description="Dataset name")
    source_type: str = Field(..., description="Source type: csv or json")


class DatasetResponse(BaseModel):
    id: str
    name: str
    source_type: str
    file_name: str
    row_count: int
    valid_row_count: int
    rejected_row_count: int
    status: str
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DatasetIngestionResponse(BaseModel):
    dataset_id: str
    rows_received: int
    rows_valid: int
    rows_rejected: int
    status: str
    quality_score: Optional[float] = None
    warnings: Optional[list] = None
