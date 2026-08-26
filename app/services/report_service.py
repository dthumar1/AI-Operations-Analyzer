from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.exceptions import KPICalculationException
from app.core.logging import get_logger
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.analysis_run_repository import AnalysisRunRepository
from app.services.kpi_service import KPIService
from app.services.anomaly_service import AnomalyService
from app.services.root_cause_service import RootCauseService
from app.services.llm_service import LLMService
import uuid

logger = get_logger(__name__)


class ReportService:
    """Service for generating comprehensive operational reports."""
    
    def __init__(self, db: Session):
        self.db = db
        self.dataset_repo = DatasetRepository(db)
        self.analysis_repo = AnalysisRunRepository(db)
        self.kpi_service = KPIService(db)
        self.anomaly_service = AnomalyService(db)
        self.root_cause_service = RootCauseService(db)
        self.llm_service = LLMService()
    
    async def generate_report(
        self,
        dataset_id: str,
        name: str,
        report_type: str,
        date_range_start: Optional[datetime] = None,
        date_range_end: Optional[datetime] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive operational report.
        """
        try:
            logger.info(f"Generating {report_type} report for dataset {dataset_id}")
            
            # Verify dataset exists
            dataset = self.dataset_repo.get_by_id(dataset_id)
            
            # Get KPI summary
            kpi_results = await self.kpi_service.calculate_kpis(
                dataset_id=dataset_id,
                start_date=date_range_start,
                end_date=date_range_end,
                site=filters.get("site") if filters else None,
                department=filters.get("department") if filters else None
            )
            
            # Get anomaly summary
            anomaly_results = await self.anomaly_service.get_anomaly_summary(
                dataset_id=dataset_id,
                start_date=date_range_start,
                end_date=date_range_end
            )
            
            # Identify best and worst performing metrics
            best_metrics, worst_metrics = self._analyze_metric_performance(kpi_results)
            
            # Generate root cause analysis for critical anomalies
            root_cause_analysis = None
            if anomaly_results["total_anomalies"] > 0:
                # Get the most significant anomaly
                critical_anomalies = [
                    (metric, data) for metric, data in anomaly_results["anomalies_by_metric"].items()
                    if isinstance(data, dict) and data.get("total_anomalies", 0) > 0
                ]
                if critical_anomalies:
                    # Analyze the metric with most anomalies
                    top_anomaly_metric = max(critical_anomalies, key=lambda x: x[1].get("total_anomalies", 0))
                    if top_anomaly_metric[1].get("anomalies"):
                        # Use the first anomaly for root cause analysis
                        first_anomaly = top_anomaly_metric[1]["anomalies"][0]
                        try:
                            root_cause_analysis = await self.root_cause_service.analyze_root_cause(
                                dataset_id=dataset_id,
                                metric_name=top_anomaly_metric[0],
                                timestamp=datetime.fromisoformat(first_anomaly["timestamp"].replace("Z", "+00:00")),
                                site=first_anomaly.get("site"),
                                department=first_anomaly.get("department")
                            )
                        except Exception as e:
                            logger.warning(f"Root cause analysis failed: {str(e)}")
            
            # Generate AI recommendations
            recommendations = None
            try:
                ai_recommendations = await self.llm_service.generate_recommendations(
                    dataset_name=dataset.name,
                    period_start=date_range_start.isoformat() if date_range_start else "Not specified",
                    period_end=date_range_end.isoformat() if date_range_end else "Not specified",
                    primary_issues=[f"Anomalies detected: {anomaly_results['total_anomalies']}"],
                    root_cause_summary=root_cause_analysis or {},
                    kpi_trend_summary=kpi_results,
                    anomaly_details=anomaly_results.get("anomalies_by_metric", {})
                )
                recommendations = ai_recommendations
            except Exception as e:
                logger.warning(f"AI recommendations failed: {str(e)}")
            
            # Compile report
            report_data = {
                "dataset_id": dataset_id,
                "name": name,
                "report_type": report_type,
                "date_range_start": date_range_start,
                "date_range_end": date_range_end,
                "filters": filters,
                "kpi_summary": kpi_results,
                "best_metrics": best_metrics,
                "worst_metrics": worst_metrics,
                "anomalies": anomaly_results,
                "root_cause_analysis": root_cause_analysis,
                "recommendations": recommendations,
                "status": "completed"
            }
            
            logger.info(f"Successfully generated {report_type} report")
            return report_data
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            raise KPICalculationException(f"Failed to generate report: {str(e)}")
    
    def _analyze_metric_performance(self, kpi_results: Dict[str, Any]) -> tuple:
        """
        Analyze KPI results to identify best and worst performing metrics.
        """
        best_metrics = {}
        worst_metrics = {}
        
        for metric_name, metric_data in kpi_results.get("kpis", {}).items():
            if isinstance(metric_data, dict) and "value" in metric_data and metric_data["value"] is not None:
                value = metric_data["value"]
                
                # For positive metrics (higher is better)
                if metric_name in ["throughput", "plan_attainment", "productivity", "sla_achievement"]:
                    if value > 0:
                        best_metrics[metric_name] = {
                            "value": value,
                            "unit": metric_data.get("unit", "unknown"),
                            "trend": "positive" if value > (metric_data.get("min", 0) + metric_data.get("max", 0)) / 2 else "neutral"
                        }
                    else:
                        worst_metrics[metric_name] = {
                            "value": value,
                            "unit": metric_data.get("unit", "unknown"),
                            "trend": "negative"
                        }
                
                # For negative metrics (lower is better)
                elif metric_name in ["error_rate", "variance", "variance_percent"]:
                    if value < 5:  # Good performance threshold
                        best_metrics[metric_name] = {
                            "value": value,
                            "unit": metric_data.get("unit", "unknown"),
                            "trend": "positive"
                        }
                    else:
                        worst_metrics[metric_name] = {
                            "value": value,
                            "unit": metric_data.get("unit", "unknown"),
                            "trend": "negative"
                        }
        
        return best_metrics, worst_metrics
    
    async def get_executive_summary(
        self,
        dataset_id: str,
        date_range_start: Optional[datetime] = None,
        date_range_end: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Generate executive summary for high-level overview.
        """
        try:
            logger.info(f"Generating executive summary for dataset {dataset_id}")
            
            # Get dataset
            dataset = self.dataset_repo.get_by_id(dataset_id)
            
            # Get KPI summary
            kpi_results = await self.kpi_service.calculate_kpis(
                dataset_id=dataset_id,
                start_date=date_range_start,
                end_date=date_range_end
            )
            
            # Get anomaly summary
            anomaly_results = await self.anomaly_service.get_anomaly_summary(
                dataset_id=dataset_id,
                start_date=date_range_start,
                end_date=date_range_end
            )
            
            # Generate AI executive summary
            try:
                ai_summary = await self.llm_service.generate_executive_summary(
                    dataset_name=dataset.name,
                    period_start=date_range_start.isoformat() if date_range_start else "Not specified",
                    period_end=date_range_end.isoformat() if date_range_end else "Not specified",
                    site=None,
                    department=None,
                    kpi_summary=kpi_results,
                    anomalies_summary=anomaly_results.get("anomalies_by_metric", {}),
                    trends_summary={}
                )
                return ai_summary
            except Exception as e:
                logger.warning(f"AI executive summary failed: {str(e)}")
                # Return basic summary
                return {
                    "overall_assessment": "mixed" if anomaly_results["total_anomalies"] > 0 else "positive",
                    "key_insights": [
                        f"Total records analyzed: {kpi_results.get('total_records', 0)}",
                        f"Anomalies detected: {anomaly_results['total_anomalies']}",
                        "Detailed analysis available in full report"
                    ],
                    "critical_issues": [
                        f"Performance anomalies detected: {anomaly_results['total_anomalies']}"
                    ] if anomaly_results["total_anomalies"] > 0 else [],
                    "notable_achievements": [
                        "Data collection and processing successful",
                        "KPI calculations completed"
                    ],
                    "forward_look": "Continue monitoring operational metrics and address identified anomalies."
                }
            
        except Exception as e:
            logger.error(f"Executive summary generation failed: {str(e)}")
            raise KPICalculationException(f"Failed to generate executive summary: {str(e)}")
