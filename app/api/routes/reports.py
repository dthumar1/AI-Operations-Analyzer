from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.database.session import get_db
from app.services.report_service import ReportService
from app.schemas.report import ReportCreate, ReportResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/reports", response_model=dict)
async def create_report(
    request: ReportCreate,
    db: Session = Depends(get_db)
):
    """
    Generate a comprehensive operational report.
    """
    try:
        report_service = ReportService(db)
        result = await report_service.generate_report(
            dataset_id=request.dataset_id,
            name=request.name,
            report_type=request.report_type,
            date_range_start=request.date_range_start,
            date_range_end=request.date_range_end,
            filters=request.filters
        )
        return result
    except Exception as e:
        logger.error(f"Report generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report: {str(e)}"
        )


@router.get("/reports/summary")
async def get_executive_summary(
    dataset_id: str,
    date_range_start: datetime = None,
    date_range_end: datetime = None,
    db: Session = Depends(get_db)
):
    """
    Generate executive summary for high-level overview.
    """
    try:
        report_service = ReportService(db)
        result = await report_service.get_executive_summary(
            dataset_id=dataset_id,
            date_range_start=date_range_start,
            date_range_end=date_range_end
        )
        return result
    except Exception as e:
        logger.error(f"Executive summary generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate executive summary: {str(e)}"
        )
