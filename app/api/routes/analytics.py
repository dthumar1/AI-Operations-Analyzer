from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.database.session import get_db
from app.services.kpi_service import KPIService
from app.services.trend_service import TrendService
from app.services.anomaly_service import AnomalyService
from app.services.root_cause_service import RootCauseService
from app.services.llm_service import LLMService
from app.schemas.kpi import KPIRequest, KPISummaryResponse
from app.schemas.analytics import TrendRequest, TrendResponse, AISummaryRequest, AISummaryResponse
from app.schemas.anomaly import AnomalyRequest, AnomalySummaryResponse
from app.schemas.root_cause import RootCauseRequest, RootCauseResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/analytics/kpis", response_model=KPISummaryResponse)
async def calculate_kpis(
    request: KPIRequest,
    db: Session = Depends(get_db)
):
    """
    Calculate KPIs for operational data.
    """
    try:
        kpi_service = KPIService(db)
        result = await kpi_service.calculate_kpis(
            dataset_id=request.dataset_id,
            start_date=request.start_date,
            end_date=request.end_date,
            site=request.site,
            department=request.department,
            metrics=request.metrics
        )
        return result
    except Exception as e:
        logger.error(f"KPI calculation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate KPIs: {str(e)}"
        )


@router.post("/analytics/trends", response_model=TrendResponse)
async def analyze_trends(
    request: TrendRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze trends for a specific metric.
    """
    try:
        trend_service = TrendService(db)
        result = await trend_service.analyze_trends(
            dataset_id=request.dataset_id,
            metric=request.metric,
            start_date=request.start_date,
            end_date=request.end_date,
            site=request.site,
            department=request.department,
            interval=request.interval
        )
        return result
    except Exception as e:
        logger.error(f"Trend analysis failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze trends: {str(e)}"
        )


@router.post("/analytics/anomalies", response_model=AnomalySummaryResponse)
async def detect_anomalies(
    request: AnomalyRequest,
    db: Session = Depends(get_db)
):
    """
    Detect anomalies for a specific metric.
    """
    try:
        anomaly_service = AnomalyService(db)
        result = await anomaly_service.detect_anomalies(
            dataset_id=request.dataset_id,
            metric_name=request.metric_name,
            start_date=request.start_date,
            end_date=request.end_date,
            site=request.site,
            department=request.department,
            detection_method=request.detection_method
        )
        return result
    except Exception as e:
        logger.error(f"Anomaly detection failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect anomalies: {str(e)}"
        )


@router.post("/analytics/root-cause", response_model=RootCauseResponse)
async def analyze_root_cause(
    request: RootCauseRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze root cause for a specific anomaly.
    """
    try:
        root_cause_service = RootCauseService(db)
        result = await root_cause_service.analyze_root_cause(
            dataset_id=request.dataset_id,
            metric_name=request.metric_name,
            timestamp=request.timestamp,
            site=request.site,
            department=request.department
        )
        return result
    except Exception as e:
        logger.error(f"Root cause analysis failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze root cause: {str(e)}"
        )


@router.post("/analytics/summary", response_model=AISummaryResponse)
async def generate_ai_summary(
    request: AISummaryRequest,
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered summary of analysis results.
    """
    try:
        llm_service = LLMService()
        
        # This would typically use the analysis results to generate a summary
        # For now, return a basic response
        result = {
            "summary": f"AI summary for {request.analysis_type} analysis on dataset {request.dataset_id}",
            "key_findings": [
                "Analysis completed successfully",
                "Data quality metrics calculated",
                "Performance trends identified"
            ],
            "recommendations": [
                "Continue monitoring key performance indicators",
                "Address identified anomalies promptly",
                "Implement process improvements based on analysis"
            ],
            "confidence": "medium",
            "data_context": request.context
        }
        return result
    except Exception as e:
        logger.error(f"AI summary generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate AI summary: {str(e)}"
        )
