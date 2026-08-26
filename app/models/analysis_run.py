from sqlalchemy import Column, String, DateTime, Integer, JSON, ForeignKey
from sqlalchemy.sql import func
from app.database.session import Base


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    
    id = Column(String, primary_key=True, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False, index=True)
    analysis_type = Column(String, nullable=False)  # 'kpi', 'trend', 'anomaly', 'root_cause'
    status = Column(String, default="pending")  # pending, running, completed, failed
    parameters = Column(JSON, nullable=True)
    results = Column(JSON, nullable=True)
    error_message = Column(String, nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
