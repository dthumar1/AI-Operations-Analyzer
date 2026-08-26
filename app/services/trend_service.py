import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.exceptions import KPICalculationException
from app.core.logging import get_logger
from app.repositories.operational_record_repository import OperationalRecordRepository
from app.analytics.statistics import Statistics
from app.analytics.calculations import KPICalculations

logger = get_logger(__name__)


class TrendService:
    """Service for analyzing operational trends and patterns."""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = OperationalRecordRepository(db)
        self.statistics = Statistics()
        self.calculations = KPICalculations()
    
    async def analyze_trends(
        self,
        dataset_id: str,
        metric: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        site: Optional[str] = None,
        department: Optional[str] = None,
        interval: str = "daily"
    ) -> Dict[str, Any]:
        """
        Analyze trends for a specific metric over time.
        """
        try:
            logger.info(f"Analyzing trends for metric {metric} in dataset {dataset_id}")
            
            # Get operational records
            records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=start_date,
                end_date=end_date,
                site=site,
                department=department
            )
            
            if not records:
                return {
                    "metric": metric,
                    "period_start": start_date,
                    "period_end": end_date,
                    "interval": interval,
                    "data_points": [],
                    "trend_direction": "stable",
                    "percent_change": None,
                    "moving_average": []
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
            metric_values = self._calculate_metric_values(df, metric)
            
            if not metric_values:
                return {
                    "metric": metric,
                    "period_start": start_date,
                    "period_end": end_date,
                    "interval": interval,
                    "data_points": [],
                    "trend_direction": "stable",
                    "percent_change": None,
                    "moving_average": []
                }
            
            # Aggregate by interval
            aggregated_data = self.statistics.calculate_aggregate_by_interval(
                metric_values,
                "value",
                "timestamp",
                interval
            )
            
            # Calculate trend direction
            values = [point["value"] for point in aggregated_data if point["value"] is not None]
            trend_direction = self.statistics.calculate_trend_direction(values)
            
            # Calculate percent change
            percent_change = None
            if len(values) >= 2:
                percent_change = self.statistics.calculate_percent_change(values[-1], values[0])
            
            # Calculate moving average
            moving_average = self.statistics.calculate_moving_average(values, window_size=min(5, len(values)))
            
            logger.info(f"Successfully analyzed trends for metric {metric}")
            
            return {
                "metric": metric,
                "period_start": start_date,
                "period_end": end_date,
                "interval": interval,
                "data_points": aggregated_data,
                "trend_direction": trend_direction,
                "percent_change": percent_change,
                "moving_average": moving_average
            }
            
        except Exception as e:
            logger.error(f"Trend analysis failed: {str(e)}")
            raise KPICalculationException(f"Failed to analyze trends: {str(e)}")
    
    def _calculate_metric_values(self, df: pd.DataFrame, metric: str) -> List[Dict[str, Any]]:
        """
        Calculate metric values for each record.
        """
        metric_values = []
        
        for _, row in df.iterrows():
            try:
                value = None
                if metric == "throughput":
                    if pd.notna(row['processed_units']) and pd.notna(row['labor_hours']) and row['labor_hours'] > 0:
                        value = self.calculations.calculate_throughput(row['processed_units'], row['labor_hours'])
                elif metric == "plan_attainment":
                    if pd.notna(row['processed_units']) and pd.notna(row['planned_units']) and row['planned_units'] > 0:
                        value = self.calculations.calculate_plan_attainment(row['processed_units'], row['planned_units'])
                elif metric == "error_rate":
                    if pd.notna(row['errors']) and pd.notna(row['processed_units']) and row['processed_units'] > 0:
                        value = self.calculations.calculate_error_rate(row['errors'], row['processed_units'])
                elif metric == "productivity":
                    if pd.notna(row['processed_units']) and pd.notna(row['labor_hours']) and row['labor_hours'] > 0:
                        value = self.calculations.calculate_productivity(row['processed_units'], row['labor_hours'])
                elif metric == "processed_units":
                    value = row['processed_units']
                elif metric == "errors":
                    value = row['errors']
                elif metric == "labor_hours":
                    value = row['labor_hours']
                
                if value is not None:
                    metric_values.append({
                        "timestamp": row['timestamp'],
                        "value": value,
                        "site": row['site'],
                        "department": row['department']
                    })
            except Exception:
                continue
        
        return metric_values
    
    async def compare_periods(
        self,
        dataset_id: str,
        metric: str,
        current_start: datetime,
        current_end: datetime,
        baseline_start: datetime,
        baseline_end: datetime,
        site: Optional[str] = None,
        department: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compare performance between current period and baseline period.
        """
        try:
            logger.info(f"Comparing periods for metric {metric}")
            
            # Get current period data
            current_records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=current_start,
                end_date=current_end,
                site=site,
                department=department
            )
            
            # Get baseline period data
            baseline_records = self.record_repo.get_by_dataset_filtered(
                dataset_id=dataset_id,
                start_date=baseline_start,
                end_date=baseline_end,
                site=site,
                department=department
            )
            
            # Calculate metric values for both periods
            current_df = pd.DataFrame([{
                "timestamp": r.timestamp,
                "processed_units": r.processed_units,
                "planned_units": r.planned_units,
                "labor_hours": r.labor_hours,
                "errors": r.errors,
                "sla_target": r.sla_target
            } for r in current_records])
            
            baseline_df = pd.DataFrame([{
                "timestamp": r.timestamp,
                "processed_units": r.processed_units,
                "planned_units": r.planned_units,
                "labor_hours": r.labor_hours,
                "errors": r.errors,
                "sla_target": r.sla_target
            } for r in baseline_records])
            
            current_values = self._calculate_metric_values(current_df, metric)
            baseline_values = self._calculate_metric_values(baseline_df, metric)
            
            current_metric_values = [v["value"] for v in current_values if v["value"] is not None]
            baseline_metric_values = [v["value"] for v in baseline_values if v["value"] is not None]
            
            # Calculate comparison
            comparison = self.statistics.calculate_baseline_comparison(
                current_metric_values,
                baseline_metric_values
            )
            
            logger.info(f"Successfully compared periods for metric {metric}")
            
            return {
                "metric": metric,
                "current_period": {
                    "start": current_start,
                    "end": current_end,
                    "record_count": len(current_records),
                    "mean": comparison.get("current_mean"),
                    "values": current_metric_values
                },
                "baseline_period": {
                    "start": baseline_start,
                    "end": baseline_end,
                    "record_count": len(baseline_records),
                    "mean": comparison.get("baseline_mean"),
                    "values": baseline_metric_values
                },
                "comparison": comparison
            }
            
        except Exception as e:
            logger.error(f"Period comparison failed: {str(e)}")
            raise KPICalculationException(f"Failed to compare periods: {str(e)}")
    
    async def get_site_performance(
        self,
        dataset_id: str,
        metric: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get performance breakdown by site.
        """
        try:
            sites = self.record_repo.get_sites(dataset_id)
            site_performance = {}
            
            for site in sites:
                records = self.record_repo.get_by_dataset_filtered(
                    dataset_id=dataset_id,
                    start_date=start_date,
                    end_date=end_date,
                    site=site
                )
                
                df = pd.DataFrame([{
                    "timestamp": r.timestamp,
                    "processed_units": r.processed_units,
                    "planned_units": r.planned_units,
                    "labor_hours": r.labor_hours,
                    "errors": r.errors,
                    "sla_target": r.sla_target
                } for r in records])
                
                metric_values = self._calculate_metric_values(df, metric)
                values = [v["value"] for v in metric_values if v["value"] is not None]
                
                if values:
                    site_performance[site] = {
                        "mean": sum(values) / len(values),
                        "min": min(values),
                        "max": max(values),
                        "count": len(values)
                    }
            
            return {
                "metric": metric,
                "period_start": start_date,
                "period_end": end_date,
                "site_performance": site_performance
            }
            
        except Exception as e:
            logger.error(f"Site performance analysis failed: {str(e)}")
            raise KPICalculationException(f"Failed to analyze site performance: {str(e)}")
    
    async def get_department_performance(
        self,
        dataset_id: str,
        metric: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get performance breakdown by department.
        """
        try:
            departments = self.record_repo.get_departments(dataset_id)
            department_performance = {}
            
            for department in departments:
                records = self.record_repo.get_by_dataset_filtered(
                    dataset_id=dataset_id,
                    start_date=start_date,
                    end_date=end_date,
                    department=department
                )
                
                df = pd.DataFrame([{
                    "timestamp": r.timestamp,
                    "processed_units": r.processed_units,
                    "planned_units": r.planned_units,
                    "labor_hours": r.labor_hours,
                    "errors": r.errors,
                    "sla_target": r.sla_target
                } for r in records])
                
                metric_values = self._calculate_metric_values(df, metric)
                values = [v["value"] for v in metric_values if v["value"] is not None]
                
                if values:
                    department_performance[department] = {
                        "mean": sum(values) / len(values),
                        "min": min(values),
                        "max": max(values),
                        "count": len(values)
                    }
            
            return {
                "metric": metric,
                "period_start": start_date,
                "period_end": end_date,
                "department_performance": department_performance
            }
            
        except Exception as e:
            logger.error(f"Department performance analysis failed: {str(e)}")
            raise KPICalculationException(f"Failed to analyze department performance: {str(e)}")
