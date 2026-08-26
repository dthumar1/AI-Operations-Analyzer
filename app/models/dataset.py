from sqlalchemy import Column, String, DateTime, Integer, JSON, Float
from sqlalchemy.sql import func
from app.database.session import Base


class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    source_type = Column(String, nullable=False)  # 'csv' or 'json'
    file_name = Column(String, nullable=False)
    row_count = Column(Integer, default=0)
    valid_row_count = Column(Integer, default=0)
    rejected_row_count = Column(Integer, default=0)
    status = Column(String, default="uploaded")  # uploaded, processed, failed
    metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
