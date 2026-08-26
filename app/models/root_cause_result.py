from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Text
from sqlalchemy.sql import func
from app.database.session import Base


class RootCauseResult(Base):
    __tablename__ = "root_cause_results"
    
    id = Column(String, primary_key=True, index=True)
    analysis_run_id = Column(String, ForeignKey("analysis_runs.id"), nullable=False, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False, index=True)
    anomaly_id = Column(String, ForeignKey("anomalies.id"), nullable=True, index=True)
    primary_anomaly = Column(String, nullable=False)
    evidence = Column(JSON, nullable=True)
    ai_summary = Column(Text, nullable=True)
    potential_causes = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    confidence = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
