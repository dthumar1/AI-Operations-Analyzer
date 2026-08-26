import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.exceptions import AnomalyDetectionException
from app.core.logging import get_logger
from app.repositories.operational_record_repository import OperationalRecordRepository
from app.repositories.analysis_run_repository import AnalysisRunRepository
from app.analytics.calculations import KPICalculations
from app.analytics.statistics import Statistics
import uuid

logger = get_logger(__name__)


class RootCauseService:
    """Service for analyzing root causes of operational anomalies."""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = OperationalRecordRepository(db)
        self.analysis_repo = AnalysisRunRepository(db)
        self.calculations = KPICalculations()
        self.statistics = Statistics()
    
    async def analyze_root_cause(
        self,
        dataset_id: str,
        metric_name: str,
        timestamp: datetime,
        site: Optional[str] = None,
        department: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze root cause for a specific anomaly.
        """
        try:
            logger.info(f"Analyzing root cause for {metric_name} at {timestamp}")
            
            # Create analysis run
            analysis_run = self.analysis_repo.create({
                "dataset_id": dataset_id,
                "analysis_type": "root_cause",
                "status": "running",
                "parameters": {
                    "metric_name": metric_name,
                    "timestamp": timestamp.isoformat(),
                    "site": site,
                    "department": department
                }
            })
            
            # Get context data around the anomaly
            context_window = timedelta(hours=24)
            start_time = timestamp - context_window
            end_time = timestamp + context_window
            
            # Get baseline data (before anomaly)
            baseline_records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=start_time,
                end_date=timestamp,
                site=site,
                department=department
            )
            
            # Get current data (during/after anomaly)
            current_records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=timestamp,
                end_date=end_time,
                site=site,
                department=department
            )
            
            if not baseline_records or not current_records:
                self.analysis_repo.update_status(analysis_run.id, "completed")
                return {
                    "primary_anomaly": f"{metric_name}_anomaly",
                    "evidence": [],
                    "potential_causes": ["Insufficient data for root cause analysis"],
                    "recommendations": ["Collect more operational data"],
                    "confidence": "low"
                }
            
            # Convert to DataFrames
            baseline_df = pd.DataFrame([{
                "timestamp": r.timestamp,
                "processed_units": r.processed_units,
                "planned_units": r.planned_units,
                "labor_hours": r.labor_hours,
                "errors": r.errors,
                "sla_target": r.sla_target
            } for r in baseline_records])
            
            current_df = pd.DataFrame([{
                "timestamp": r.timestamp,
                "processed_units": r.processed_units,
                "planned_units": r.planned_units,
                "labor_hours": r.labor_hours,
                "errors": r.errors,
                "sla_target": r.sla_target
            } for r in current_records])
            
            # Generate evidence by comparing related metrics
            evidence = self._generate_evidence(baseline_df, current_df, metric_name)
            
            # Generate potential causes based on evidence
            potential_causes = self._generate_potential_causes(evidence, metric_name)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(evidence, potential_causes)
            
            # Calculate confidence
            confidence = self._calculate_confidence(evidence)
            
            # Update analysis run
            self.analysis_repo.update_status(analysis_run.id, "completed")
            self.analysis_repo.update_results(analysis_run.id, {
                "evidence": evidence,
                "potential_causes": potential_causes,
                "recommendations": recommendations,
                "confidence": confidence
            })
            
            logger.info(f"Root cause analysis completed for {metric_name}")
            
            return {
                "primary_anomaly": f"{metric_name}_anomaly",
                "evidence": evidence,
                "potential_causes": potential_causes,
                "recommendations": recommendations,
                "confidence": confidence
            }
            
        except Exception as e:
            logger.error(f"Root cause analysis failed: {str(e)}")
            self.analysis_repo.update_error(analysis_run.id, str(e))
            raise AnomalyDetectionException(f"Failed to analyze root cause: {str(e)}")
    
    def _generate_evidence(
        self,
        baseline_df: pd.DataFrame,
        current_df: pd.DataFrame,
        primary_metric: str
    ) -> List[Dict[str, Any]]:
        """Generate evidence by comparing related metrics."""
        evidence = []
        
        # Calculate baseline averages
        baseline_avg = {
            "processed_units": baseline_df['processed_units'].mean() if baseline_df['processed_units'].notna().any() else None,
            "planned_units": baseline_df['planned_units'].mean() if baseline_df['planned_units'].notna().any() else None,
            "labor_hours": baseline_df['labor_hours'].mean() if baseline_df['labor_hours'].notna().any() else None,
            "errors": baseline_df['errors'].mean() if baseline_df['errors'].notna().any() else None,
        }
        
        # Calculate current averages
        current_avg = {
            "processed_units": current_df['processed_units'].mean() if current_df['processed_units'].notna().any() else None,
            "planned_units": current_df['planned_units'].mean() if current_df['planned_units'].notna().any() else None,
            "labor_hours": current_df['labor_hours'].mean() if current_df['labor_hours'].notna().any() else None,
            "errors": current_df['errors'].mean() if current_df['errors'].notna().any() else None,
        }
        
        # Calculate changes for each metric
        for metric in ["processed_units", "planned_units", "labor_hours", "errors"]:
            if baseline_avg[metric] is not None and current_avg[metric] is not None and baseline_avg[metric] != 0:
                change_percent = ((current_avg[metric] - baseline_avg[metric]) / baseline_avg[metric]) * 100
                
                if abs(change_percent) > 10:  # Only include significant changes
                    evidence.append({
                        "metric": metric,
                        "baseline_value": baseline_avg[metric],
                        "current_value": current_avg[metric],
                        "change_percent": change_percent,
                        "significance": "high" if abs(change_percent) > 25 else "medium"
                    })
        
        # Calculate derived metrics
        if baseline_avg["processed_units"] and baseline_avg["labor_hours"] and baseline_avg["labor_hours"] > 0:
            baseline_throughput = baseline_avg["processed_units"] / baseline_avg["labor_hours"]
        else:
            baseline_throughput = None
        
        if current_avg["processed_units"] and current_avg["labor_hours"] and current_avg["labor_hours"] > 0:
            current_throughput = current_avg["processed_units"] / current_avg["labor_hours"]
        else:
            current_throughput = None
        
        if baseline_throughput and current_throughput and baseline_throughput > 0:
            throughput_change = ((current_throughput - baseline_throughput) / baseline_throughput) * 100
            if abs(throughput_change) > 10:
                evidence.append({
                    "metric": "throughput",
                    "baseline_value": baseline_throughput,
                    "current_value": current_throughput,
                    "change_percent": throughput_change,
                    "significance": "high" if abs(throughput_change) > 25 else "medium"
                })
        
        # Calculate error rate
        if baseline_avg["errors"] and baseline_avg["processed_units"] and baseline_avg["processed_units"] > 0:
            baseline_error_rate = (baseline_avg["errors"] / baseline_avg["processed_units"]) * 100
        else:
            baseline_error_rate = None
        
        if current_avg["errors"] and current_avg["processed_units"] and current_avg["processed_units"] > 0:
            current_error_rate = (current_avg["errors"] / current_avg["processed_units"]) * 100
        else:
            current_error_rate = None
        
        if baseline_error_rate and current_error_rate and baseline_error_rate > 0:
            error_rate_change = ((current_error_rate - baseline_error_rate) / baseline_error_rate) * 100
            if abs(error_rate_change) > 10:
                evidence.append({
                    "metric": "error_rate",
                    "baseline_value": baseline_error_rate,
                    "current_value": current_error_rate,
                    "change_percent": error_rate_change,
                    "significance": "high" if abs(error_rate_change) > 25 else "medium"
                })
        
        return evidence
    
    def _generate_potential_causes(self, evidence: List[Dict[str, Any]], primary_metric: str) -> List[str]:
        """Generate potential causes based on evidence."""
        causes = []
        
        # Analyze evidence to identify patterns
        labor_hours_change = next((e for e in evidence if e["metric"] == "labor_hours"), None)
        errors_change = next((e for e in evidence if e["metric"] == "errors"), None)
        throughput_change = next((e for e in evidence if e["metric"] == "throughput"), None)
        processed_units_change = next((e for e in evidence if e["metric"] == "processed_units"), None)
        
        # Generate causes based on patterns
        if labor_hours_change and labor_hours_change["change_percent"] < -15:
            causes.append("Reduced labor availability - staffing levels decreased significantly")
        
        if errors_change and errors_change["change_percent"] > 20:
            causes.append("Increased error rate - potential process or equipment issues")
        
        if throughput_change and throughput_change["change_percent"] < -15:
            causes.append("Throughput degradation - operational efficiency declined")
        
        if processed_units_change and processed_units_change["change_percent"] < -15:
            causes.append("Volume reduction - lower than expected input or demand")
        
        if labor_hours_change and labor_hours_change["change_percent"] > 15 and errors_change and errors_change["change_percent"] > 10:
            causes.append("Inefficiency - increased labor input without corresponding output improvement")
        
        # Add metric-specific causes
        if primary_metric == "throughput":
            if not labor_hours_change:
                causes.append("Potential labor availability issues (data not available)")
            if not errors_change:
                causes.append("Potential quality issues affecting throughput (data not available)")
        
        if primary_metric == "error_rate":
            causes.append("Process variability or equipment malfunction")
            causes.append("Training or procedural issues")
        
        if not causes:
            causes.append("Multiple factors may be contributing - requires further investigation")
        
        return causes
    
    def _generate_recommendations(self, evidence: List[Dict[str, Any]], causes: List[str]) -> List[str]:
        """Generate recommendations based on evidence and causes."""
        recommendations = []
        
        # Analyze evidence for actionable recommendations
        labor_hours_change = next((e for e in evidence if e["metric"] == "labor_hours"), None)
        errors_change = next((e for e in evidence if e["metric"] == "errors"), None)
        throughput_change = next((e for e in evidence if e["metric"] == "throughput"), None)
        
        if labor_hours_change and labor_hours_change["change_percent"] < -15:
            recommendations.append("Review staffing schedules and ensure adequate labor coverage")
            recommendations.append("Investigate absenteeism patterns and implement contingency plans")
        
        if errors_change and errors_change["change_percent"] > 20:
            recommendations.append("Conduct root cause analysis on error patterns")
            recommendations.append("Review equipment maintenance schedules and calibration")
            recommendations.append("Provide additional training for staff on error-prone processes")
        
        if throughput_change and throughput_change["change_percent"] < -15:
            recommendations.append("Optimize process workflows and eliminate bottlenecks")
            recommendations.append("Review equipment performance and capacity utilization")
        
        # General recommendations
        recommendations.append("Monitor leading indicators to prevent similar anomalies")
        recommendations.append("Implement automated alerts for threshold breaches")
        recommendations.append("Document and standardize best practices for consistent performance")
        
        return recommendations
    
    def _calculate_confidence(self, evidence: List[Dict[str, Any]]) -> str:
        """Calculate confidence level based on evidence quality."""
        if not evidence:
            return "low"
        
        high_significance_count = sum(1 for e in evidence if e.get("significance") == "high")
        medium_significance_count = sum(1 for e in evidence if e.get("significance") == "medium")
        
        if high_significance_count >= 2:
            return "high"
        elif high_significance_count >= 1 or medium_significance_count >= 2:
            return "medium"
        else:
            return "low"
