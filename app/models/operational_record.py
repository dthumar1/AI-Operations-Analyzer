from sqlalchemy import Column, String, DateTime, Integer, Float, JSON, ForeignKey
from sqlalchemy.sql import func
from app.database.session import Base


class OperationalRecord(Base):
    __tablename__ = "operational_records"
    
    id = Column(String, primary_key=True, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    site = Column(String, nullable=False, index=True)
    department = Column(String, nullable=False, index=True)
    processed_units = Column(Float, nullable=True)
    planned_units = Column(Float, nullable=True)
    labor_hours = Column(Float, nullable=True)
    errors = Column(Integer, nullable=True)
    sla_target = Column(Float, nullable=True)
    metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
