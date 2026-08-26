import pandas as pd
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.exceptions import DataIngestionException, DataValidationException
from app.core.logging import get_logger
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.operational_record_repository import OperationalRecordRepository
from app.services.validation_service import ValidationService
from app.services.data_quality_service import DataQualityService
import uuid

logger = get_logger(__name__)


class IngestionService:
    """Service for ingesting operational data from CSV and JSON files."""
    
    def __init__(self, db: Session):
        self.db = db
        self.dataset_repo = DatasetRepository(db)
        self.record_repo = OperationalRecordRepository(db)
        self.validation_service = ValidationService()
        self.quality_service = DataQualityService()
    
    async def ingest_csv(
        self,
        file_content: bytes,
        file_name: str,
        dataset_name: str
    ) -> Dict[str, Any]:
        """
        Ingest data from CSV file.
        """
        try:
            logger.info(f"Starting CSV ingestion for file: {file_name}")
            
            # Parse CSV
            df = pd.read_csv(file_content)
            
            return await self._process_dataframe(df, file_name, dataset_name, "csv")
            
        except Exception as e:
            logger.error(f"CSV ingestion failed: {str(e)}")
            raise DataIngestionException(f"Failed to ingest CSV file: {str(e)}")
    
    async def ingest_json(
        self,
        file_content: bytes,
        file_name: str,
        dataset_name: str
    ) -> Dict[str, Any]:
        """
        Ingest data from JSON file.
        """
        try:
            logger.info(f"Starting JSON ingestion for file: {file_name}")
            
            # Parse JSON
            data = json.loads(file_content.decode('utf-8'))
            
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                # Handle nested JSON structures
                if 'records' in data:
                    df = pd.DataFrame(data['records'])
                else:
                    df = pd.DataFrame([data])
            else:
                raise DataIngestionException("Invalid JSON structure")
            
            return await self._process_dataframe(df, file_name, dataset_name, "json")
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {str(e)}")
            raise DataIngestionException(f"Failed to parse JSON file: {str(e)}")
        except Exception as e:
            logger.error(f"JSON ingestion failed: {str(e)}")
            raise DataIngestionException(f"Failed to ingest JSON file: {str(e)}")
    
    async def _process_dataframe(
        self,
        df: pd.DataFrame,
        file_name: str,
        dataset_name: str,
        source_type: str
    ) -> Dict[str, Any]:
        """
        Process dataframe through validation, cleaning, and storage.
        """
        try:
            # Initial validation
            is_valid, validation_errors = self.validation_service.validate_dataframe(df)
            
            if not is_valid:
                critical_errors = [e for e in validation_errors if e["severity"] == "critical"]
                raise DataValidationException(
                    f"Data validation failed with {len(critical_errors)} critical errors",
                    details={"errors": critical_errors}
                )
            
            # Clean and normalize data
            df_cleaned = self._clean_dataframe(df)
            
            # Check for duplicates
            duplicate_count = self.validation_service.check_duplicates(df_cleaned)
            if duplicate_count > 0:
                df_cleaned = df_cleaned.drop_duplicates()
                logger.warning(f"Removed {duplicate_count} duplicate records")
            
            # Calculate data quality
            quality_report = self.quality_service.calculate_quality_score(df_cleaned)
            
            # Create dataset record
            dataset_data = {
                "name": dataset_name,
                "source_type": source_type,
                "file_name": file_name,
                "row_count": len(df),
                "valid_row_count": len(df_cleaned),
                "rejected_row_count": len(df) - len(df_cleaned),
                "status": "uploaded",
                "metadata": {
                    "validation_errors": validation_errors,
                    "quality_report": quality_report
                }
            }
            
            dataset = self.dataset_repo.create(dataset_data)
            
            # Convert records to database format
            records_data = self._convert_to_records(df_cleaned, dataset.id)
            
            # Bulk insert records
            if records_data:
                self.record_repo.bulk_create(records_data)
            
            # Update dataset status
            self.dataset_repo.update_status(dataset.id, "processed")
            
            logger.info(f"Successfully ingested {len(records_data)} records for dataset {dataset.id}")
            
            return {
                "dataset_id": dataset.id,
                "rows_received": len(df),
                "rows_valid": len(df_cleaned),
                "rows_rejected": len(df) - len(df_cleaned),
                "status": "processed",
                "quality_score": quality_report.get("quality_score"),
                "warnings": [e["message"] for e in validation_errors if e["severity"] != "critical"]
            }
            
        except Exception as e:
            logger.error(f"Data processing failed: {str(e)}")
            raise DataIngestionException(f"Failed to process data: {str(e)}")
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and normalize dataframe.
        """
        df_cleaned = df.copy()
        
        # Standardize column names
        df_cleaned.columns = df_cleaned.columns.str.lower().str.replace(' ', '_')
        
        # Clean timestamp column
        if 'timestamp' in df_cleaned.columns:
            df_cleaned['timestamp'] = pd.to_datetime(df_cleaned['timestamp'], errors='coerce')
            df_cleaned = df_cleaned.dropna(subset=['timestamp'])
        
        # Clean numeric columns
        numeric_columns = ['processed_units', 'planned_units', 'labor_hours', 'errors', 'sla_target']
        for col in numeric_columns:
            if col in df_cleaned.columns:
                df_cleaned[col] = pd.to_numeric(df_cleaned[col], errors='coerce')
        
        # Clean string columns
        string_columns = ['site', 'department']
        for col in string_columns:
            if col in df_cleaned.columns:
                df_cleaned[col] = df_cleaned[col].astype(str).str.strip()
                df_cleaned = df_cleaned[df_cleaned[col] != 'nan']
        
        # Remove rows with all NaN values
        df_cleaned = df_cleaned.dropna(how='all')
        
        return df_cleaned
    
    def _convert_to_records(self, df: pd.DataFrame, dataset_id: str) -> List[Dict[str, Any]]:
        """
        Convert dataframe rows to operational record format.
        """
        records_data = []
        
        for _, row in df.iterrows():
            record = {
                "dataset_id": dataset_id,
                "timestamp": row.get('timestamp'),
                "site": row.get('site'),
                "department": row.get('department'),
                "processed_units": row.get('processed_units'),
                "planned_units": row.get('planned_units'),
                "labor_hours": row.get('labor_hours'),
                "errors": int(row.get('errors', 0)) if pd.notna(row.get('errors')) else None,
                "sla_target": row.get('sla_target'),
                "metadata": {}
            }
            records_data.append(record)
        
        return records_data
    
    def get_ingestion_status(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get ingestion status for a dataset.
        """
        dataset = self.dataset_repo.get_by_id(dataset_id)
        
        return {
            "dataset_id": dataset.id,
            "name": dataset.name,
            "status": dataset.status,
            "row_count": dataset.row_count,
            "valid_row_count": dataset.valid_row_count,
            "rejected_row_count": dataset.rejected_row_count,
            "created_at": dataset.created_at.isoformat() if dataset.created_at else None,
            "metadata": dataset.metadata
        }
