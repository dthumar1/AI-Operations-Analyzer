from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.analysis_run import AnalysisRun
from app.core.exceptions import DatabaseException
import uuid


class AnalysisRunRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, run_data: dict) -> AnalysisRun:
        try:
            run = AnalysisRun(
                id=str(uuid.uuid4()),
                **run_data
            )
            self.db.add(run)
            self.db.commit()
            self.db.refresh(run)
            return run
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to create analysis run: {str(e)}")
    
    def get_by_id(self, run_id: str) -> Optional[AnalysisRun]:
        return self.db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
    
    def get_by_dataset(self, dataset_id: str) -> List[AnalysisRun]:
        return self.db.query(AnalysisRun)\
            .filter(AnalysisRun.dataset_id == dataset_id)\
            .order_by(AnalysisRun.started_at.desc())\
            .all()
    
    def update_status(self, run_id: str, status: str) -> AnalysisRun:
        try:
            run = self.get_by_id(run_id)
            if not run:
                raise DatabaseException(f"Analysis run {run_id} not found")
            
            run.status = status
            if status in ["completed", "failed"]:
                run.completed_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(run)
            return run
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to update analysis run status: {str(e)}")
    
    def update_results(self, run_id: str, results: dict) -> AnalysisRun:
        try:
            run = self.get_by_id(run_id)
            if not run:
                raise DatabaseException(f"Analysis run {run_id} not found")
            
            run.results = results
            self.db.commit()
            self.db.refresh(run)
            return run
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to update analysis run results: {str(e)}")
    
    def update_error(self, run_id: str, error_message: str) -> AnalysisRun:
        try:
            run = self.get_by_id(run_id)
            if not run:
                raise DatabaseException(f"Analysis run {run_id} not found")
            
            run.error_message = error_message
            run.status = "failed"
            run.completed_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(run)
            return run
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to update analysis run error: {str(e)}")
