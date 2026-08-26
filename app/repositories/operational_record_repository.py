from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.operational_record import OperationalRecord
from app.core.exceptions import DatabaseException
import uuid


class OperationalRecordRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, record_data: dict) -> OperationalRecord:
        try:
            record = OperationalRecord(
                id=str(uuid.uuid4()),
                **record_data
            )
            self.db.add(record)
            self.db.commit()
            self.db.refresh(record)
            return record
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to create operational record: {str(e)}")
    
    def bulk_create(self, records_data: List[dict]) -> List[OperationalRecord]:
        try:
            records = [
                OperationalRecord(id=str(uuid.uuid4()), **data)
                for data in records_data
            ]
            self.db.bulk_save_objects(records)
            self.db.commit()
            return records
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to bulk create operational records: {str(e)}")
    
    def get_by_id(self, record_id: str) -> Optional[OperationalRecord]:
        return self.db.query(OperationalRecord).filter(OperationalRecord.id == record_id).first()
    
    def get_by_dataset(self, dataset_id: str, skip: int = 0, limit: int = 1000) -> List[OperationalRecord]:
        return self.db.query(OperationalRecord)\
            .filter(OperationalRecord.dataset_id == dataset_id)\
            .offset(skip)\
            .limit(limit)\
            .all()
    
    def get_by_dataset_filtered(
        self,
        dataset_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        site: Optional[str] = None,
        department: Optional[str] = None
    ) -> List[OperationalRecord]:
        query = self.db.query(OperationalRecord).filter(OperationalRecord.dataset_id == dataset_id)
        
        if start_date:
            query = query.filter(OperationalRecord.timestamp >= start_date)
        if end_date:
            query = query.filter(OperationalRecord.timestamp <= end_date)
        if site:
            query = query.filter(OperationalRecord.site == site)
        if department:
            query = query.filter(OperationalRecord.department == department)
        
        return query.all()
    
    def get_sites(self, dataset_id: str) -> List[str]:
        sites = self.db.query(OperationalRecord.site)\
            .filter(OperationalRecord.dataset_id == dataset_id)\
            .distinct()\
            .all()
        return [site[0] for site in sites]
    
    def get_departments(self, dataset_id: str) -> List[str]:
        departments = self.db.query(OperationalRecord.department)\
            .filter(OperationalRecord.dataset_id == dataset_id)\
            .distinct()\
            .all()
        return [dept[0] for dept in departments]
    
    def delete_by_dataset(self, dataset_id: str) -> int:
        try:
            count = self.db.query(OperationalRecord)\
                .filter(OperationalRecord.dataset_id == dataset_id)\
                .delete()
            self.db.commit()
            return count
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to delete records for dataset: {str(e)}")
