import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.exceptions import AnomalyDetectionException
from app.core.logging import get_logger
from app.repositories.operational_record_repository import OperationalRecordRepository
from app.repositories.analysis_run_repository import AnalysisRunRepository
from app.analytics.anomaly_detection import AnomalyDetection
from app.analytics.calculations import KPICalculations
import uuid

logger = get_logger(__name__)


class AnomalyService:
    """Service for detecting anomalies in operational metrics."""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = OperationalRecordRepository(db)
        self.analysis_repo = AnalysisRunRepository(db)
        self.anomaly_detector = AnomalyDetection()
        self.calculations = KPICalculations()
    
    async def detect_anomalies(
        self,
        dataset_id: str,
        metric_name: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        site: Optional[str] = None,
        department: Optional[str] = None,
        detection_method: str = "zscore"
    ) -> Dict[str, Any]:
        """
        Detect anomalies for a specific metric.
        """
        try:
            logger.info(f"Detecting anomalies for metric {metric_name} using {detection_method}")
            
            # Create analysis run
            analysis_run = self.analysis_repo.create({
                "dataset_id": dataset_id,
                "analysis_type": "anomaly",
                "status": "running",
                "parameters": {
                    "metric_name": metric_name,
                    "start_date": start_date.isoformat() if start_date else None,
                    "end_date": end_date.isoformat() if end_date else None,
                    "site": site,
                    "department": department,
                    "detection_method": detection_method
                }
            })
            
            # Get operational records
            records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=start_date,
                end_date=end_date,
                site=site,
                department=department
            )
            
            if not records:
                self.analysis_repo.update_status(analysis_run.id, "completed")
                return {
                    "dataset_id": dataset_id,
                    "metric_name": metric_name,
                    "total_anomalies": 0,
                    "severity_breakdown": {},
                    "anomalies": []
                }
            
            # Convert to DataFrame
            df = pd.DataFrame([{
                "timestamp": r.timestamp,
                "site": r.site,
                "department": r.department,
                "processed_units": r.processed_units,
                "planned_units": r.planned_units,
                "labor_hours": r.labor_hours,
                "errors": r.errors,
                "sla_target": r.sla_target
            } for r in records])
            
            # Calculate metric values
            metric_data = self._calculate_metric_data(df, metric_name)
            
            if not metric_data:
                self.analysis_repo.update_status(analysis_run.id, "completed")
                return {
                    "dataset_id": dataset_id,
                    "metric_name": metric_name,
                    "total_anomalies": 0,
                    "severity_breakdown": {},
                    "anomalies": []
                }
            
            # Detect anomalies based on method
            anomalies = []
            if detection_method == "zscore":
                anomalies = self._detect_zscore_anomalies(metric_data, metric_name)
            elif detection_method == "iqr":
                anomalies = self._detect_iqr_anomalies(metric_data, metric_name)
            elif detection_method == "rolling_average":
                anomalies = self._detect_rolling_anomalies(metric_data, metric_name)
            else:
                raise AnomalyDetectionException(f"Unknown detection method: {detection_method}")
            
            # Calculate severity breakdown
            severity_breakdown = {}
            for anomaly in anomalies:
                severity = anomaly["severity"]
                severity_breakdown[severity] = severity_breakdown.get(severity, 0) + 1
            
            # Update analysis run
            self.analysis_repo.update_status(analysis_run.id, "completed")
            self.analysis_repo.update_results(analysis_run.id, {
                "anomalies_detected": len(anomalies),
                "severity_breakdown": severity_breakdown
            })
            
            logger.info(f"Detected {len(anomalies)} anomalies for metric {metric_name}")
            
            return {
                "dataset_id": dataset_id,
                "metric_name": metric_name,
                "total_anomalies": len(anomalies),
                "severity_breakdown": severity_breakdown,
                "anomalies": anomalies
            }
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {str(e)}")
            self.analysis_repo.update_error(analysis_run.id, str(e))
            raise AnomalyDetectionException(f"Failed to detect anomalies: {str(e)}")
    
    def _calculate_metric_data(self, df: pd.DataFrame, metric_name: str) -> List[Dict[str, Any]]:
        """Calculate metric values for anomaly detection."""
        metric_data = []
        
        for _, row in df.iterrows():
            try:
                value = None
                if metric_name == "throughput":
                    if pd.notna(row['processed_units']) and pd.notna(row['labor_hours']) and row['labor_hours'] > 0:
                        value = self.calculations.calculate_throughput(row['processed_units'], row['labor_hours'])
                elif metric_name == "plan_attainment":
                    if pd.notna(row['processed_units']) and pd.notna(row['planned_units']) and row['planned_units'] > 0:
                        value = self.calculations.calculate_plan_attainment(row['processed_units'], row['planned_units'])
                elif metric_name == "error_rate":
                    if pd.notna(row['errors']) and pd.notna(row['processed_units']) and row['processed_units'] > 0:
                        value = self.calculations.calculate_error_rate(row['errors'], row['processed_units'])
                elif metric_name == "productivity":
                    if pd.notna(row['processed_units']) and pd.notna(row['labor_hours']) and row['labor_hours'] > 0:
                        value = self.calculations.calculate_productivity(row['processed_units'], row['labor_hours'])
                elif metric_name == "processed_units":
                    value = row['processed_units']
                elif metric_name == "errors":
                    value = row['errors']
                elif metric_name == "labor_hours":
                    value = row['labor_hours']
                
                if value is not None:
                    metric_data.append({
                        "timestamp": row['timestamp'],
                        "value": value,
                        "site": row['site'],
                        "department": row['department']
                    })
            except Exception:
                continue
        
        return metric_data
    
    def _detect_zscore_anomalies(self, metric_data: List[Dict[str, Any]], metric_name: str) -> List[Dict[str, Any]]:
        """Detect anomalies using Z-score method."""
        values = [item["value"] for item in metric_data]
        
        try:
            detected = self.anomaly_detector.detect_zscore_anomalies(values)
        except AnomalyDetectionException as e:
            logger.warning(f"Z-score detection failed: {str(e)}")
            return []
        
        anomalies = []
        for index, value, zscore, severity in detected:
            item = metric_data[index]
            expected_value = self.anomaly_detector.calculate_expected_value(values)
            deviation_percent = self.anomaly_detector.calculate_deviation_percent(value, expected_value)
            
            anomalies.append({
                "timestamp": item["timestamp"].isoformat() if hasattr(item["timestamp"], 'isoformat') else str(item["timestamp"]),
                "expected_value": expected_value,
                "actual_value": value,
                "deviation_percent": deviation_percent,
                "severity": severity,
                "detection_method": "zscore",
                "site": item["site"],
                "department": item["department"],
                "zscore": zscore
            })
        
        return anomalies
    
    def _detect_iqr_anomalies(self, metric_data: List[Dict[str, Any]], metric_name: str) -> List[Dict[str, Any]]:
        """Detect anomalies using IQR method."""
        values = [item["value"] for item in metric_data]
        
        try:
            detected = self.anomaly_detector.detect_iqr_anomalies(values)
        except AnomalyDetectionException as e:
            logger.warning(f"IQR detection failed: {str(e)}")
            return []
        
        anomalies = []
        for index, value, iqr_distance, severity in detected:
            item = metric_data[index]
            expected_value = self.anomaly_detector.calculate_expected_value(values)
            deviation_percent = self.anomaly_detector.calculate_deviation_percent(value, expected_value)
            
            anomalies.append({
                "timestamp": item["timestamp"].isoformat() if hasattr(item["timestamp"], 'isoformat') else str(item["timestamp"]),
                "expected_value": expected_value,
                "actual_value": value,
                "deviation_percent": deviation_percent,
                "severity": severity,
                "detection_method": "iqr",
                "site": item["site"],
                "department": item["department"],
                "iqr_distance": iqr_distance
            })
        
        return anomalies
    
    def _detect_rolling_anomalies(self, metric_data: List[Dict[str, Any]], metric_name: str) -> List[Dict[str, Any]]:
        """Detect anomalies using rolling average method."""
        values = [item["value"] for item in metric_data]
        
        try:
            detected = self.anomaly_detector.detect_rolling_average_anomalies(values)
        except AnomalyDetectionException as e:
            logger.warning(f"Rolling average detection failed: {str(e)}")
            return []
        
        anomalies = []
        for index, value, deviation, severity in detected:
            item = metric_data[index]
            expected_value = self.anomaly_detector.calculate_expected_value(values)
            deviation_percent = self.anomaly_detector.calculate_deviation_percent(value, expected_value)
            
            anomalies.append({
                "timestamp": item["timestamp"].isoformat() if hasattr(item["timestamp"], 'isoformat') else str(item["timestamp"]),
                "expected_value": expected_value,
                "actual_value": value,
                "deviation_percent": deviation_percent,
                "severity": severity,
                "detection_method": "rolling_average",
                "site": item["site"],
                "department": item["department"],
                "rolling_deviation": deviation
            })
        
        return anomalies
    
    async def get_anomaly_summary(
        self,
        dataset_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get summary of anomalies across all metrics.
        """
        try:
            logger.info(f"Getting anomaly summary for dataset {dataset_id}")
            
            metrics = ["throughput", "plan_attainment", "error_rate", "productivity", "processed_units", "errors", "labor_hours"]
            
            all_anomalies = {}
            total_anomalies = 0
            overall_severity_breakdown = {}
            
            for metric in metrics:
                try:
                    result = await self.detect_anomalies(
                        dataset_id=dataset_id,
                        metric_name=metric,
                        start_date=start_date,
                        end_date=end_date,
                        detection_method="zscore"
                    )
                    
                    all_anomalies[metric] = result
                    total_anomalies += result["total_anomalies"]
                    
                    for severity, count in result["severity_breakdown"].items():
                        overall_severity_breakdown[severity] = overall_severity_breakdown.get(severity, 0) + count
                        
                except Exception as e:
                    logger.warning(f"Failed to detect anomalies for {metric}: {str(e)}")
                    all_anomalies[metric] = {"error": str(e)}
            
            return {
                "dataset_id": dataset_id,
                "period_start": start_date,
                "period_end": end_date,
                "total_anomalies": total_anomalies,
                "severity_breakdown": overall_severity_breakdown,
                "anomalies_by_metric": all_anomalies
            }
            
        except Exception as e:
            logger.error(f"Anomaly summary failed: {str(e)}")
            raise AnomalyDetectionException(f"Failed to get anomaly summary: {str(e)}")
