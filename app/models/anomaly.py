from sqlalchemy import Column, String, DateTime, Float, JSON, ForeignKey
from sqlalchemy.sql import func
from app.database.session import Base


class Anomaly(Base):
    __tablename__ = "anomalies"
    
    id = Column(String, primary_key=True, index=True)
    analysis_run_id = Column(String, ForeignKey("analysis_runs.id"), nullable=False, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False, index=True)
    metric_name = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    expected_value = Column(Float, nullable=True)
    actual_value = Column(Float, nullable=True)
    deviation_percent = Column(Float, nullable=True)
    severity = Column(String, nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    detection_method = Column(String, nullable=False)  # zscore, iqr, isolation_forest
    site = Column(String, nullable=True, index=True)
    department = Column(String, nullable=True, index=True)
    context_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
