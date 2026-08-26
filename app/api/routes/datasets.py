from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.repositories.dataset_repository import DatasetRepository
from app.services.ingestion_service import IngestionService
from app.schemas.dataset import DatasetCreate, DatasetResponse, DatasetIngestionResponse
from app.core.logging import get_logger
from app.core.security import sanitize_filename

router = APIRouter()
logger = get_logger(__name__)


@router.post("/datasets", response_model=DatasetIngestionResponse)
async def upload_dataset(
    name: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and ingest a CSV or JSON dataset.
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.csv', '.json')):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only CSV and JSON files are supported"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Determine source type
        source_type = "csv" if file.filename.lower().endswith('.csv') else "json"
        
        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        
        # Ingest data
        ingestion_service = IngestionService(db)
        
        if source_type == "csv":
            result = await ingestion_service.ingest_csv(file_content, safe_filename, name)
        else:
            result = await ingestion_service.ingest_json(file_content, safe_filename, name)
        
        logger.info(f"Successfully uploaded dataset: {result['dataset_id']}")
        return result
        
    except Exception as e:
        logger.error(f"Dataset upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload dataset: {str(e)}"
        )


@router.get("/datasets", response_model=List[DatasetResponse])
async def list_datasets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all datasets.
    """
    try:
        dataset_repo = DatasetRepository(db)
        datasets = dataset_repo.get_all(skip=skip, limit=limit)
        return datasets
    except Exception as e:
        logger.error(f"Failed to list datasets: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list datasets: {str(e)}"
        )


@router.get("/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific dataset by ID.
    """
    try:
        dataset_repo = DatasetRepository(db)
        dataset = dataset_repo.get_by_id(dataset_id)
        return dataset
    except Exception as e:
        logger.error(f"Failed to get dataset {dataset_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset not found: {str(e)}"
        )


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(
    dataset_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a dataset by ID.
    """
    try:
        dataset_repo = DatasetRepository(db)
        dataset_repo.delete(dataset_id)
        return {"message": f"Dataset {dataset_id} deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete dataset {dataset_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete dataset: {str(e)}"
        )
