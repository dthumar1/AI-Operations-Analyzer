from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Text
from sqlalchemy.sql import func
from app.database.session import Base


class Report(Base):
    __tablename__ = "reports"
    
    id = Column(String, primary_key=True, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False, index=True)
    name = Column(String, nullable=False)
    report_type = Column(String, nullable=False)  # 'summary', 'detailed', 'executive'
    date_range_start = Column(DateTime(timezone=True), nullable=True)
    date_range_end = Column(DateTime(timezone=True), nullable=True)
    filters = Column(JSON, nullable=True)
    kpi_summary = Column(JSON, nullable=True)
    best_metrics = Column(JSON, nullable=True)
    worst_metrics = Column(JSON, nullable=True)
    anomalies = Column(JSON, nullable=True)
    root_cause_analysis = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    status = Column(String, default="generating")  # generating, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
