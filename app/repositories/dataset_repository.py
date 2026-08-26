from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.dataset import Dataset
from app.core.exceptions import DatabaseException, ResourceNotFoundException
import uuid


class DatasetRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, dataset_data: dict) -> Dataset:
        try:
            dataset = Dataset(
                id=str(uuid.uuid4()),
                **dataset_data
            )
            self.db.add(dataset)
            self.db.commit()
            self.db.refresh(dataset)
            return dataset
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to create dataset: {str(e)}")
    
    def get_by_id(self, dataset_id: str) -> Optional[Dataset]:
        dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            raise ResourceNotFoundException(f"Dataset {dataset_id} not found")
        return dataset
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Dataset]:
        return self.db.query(Dataset).offset(skip).limit(limit).all()
    
    def update(self, dataset_id: str, update_data: dict) -> Dataset:
        try:
            dataset = self.get_by_id(dataset_id)
            for key, value in update_data.items():
                setattr(dataset, key, value)
            self.db.commit()
            self.db.refresh(dataset)
            return dataset
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to update dataset: {str(e)}")
    
    def delete(self, dataset_id: str) -> bool:
        try:
            dataset = self.get_by_id(dataset_id)
            self.db.delete(dataset)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseException(f"Failed to delete dataset: {str(e)}")
    
    def update_status(self, dataset_id: str, status: str) -> Dataset:
        return self.update(dataset_id, {"status": status})
    
    def update_counts(self, dataset_id: str, row_count: int, valid_count: int, rejected_count: int) -> Dataset:
        return self.update(dataset_id, {
            "row_count": row_count,
            "valid_row_count": valid_count,
            "rejected_row_count": rejected_count
        })
