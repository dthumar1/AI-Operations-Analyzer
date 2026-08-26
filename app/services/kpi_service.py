import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.exceptions import KPICalculationException
from app.core.logging import get_logger
from app.repositories.operational_record_repository import OperationalRecordRepository
from app.repositories.analysis_run_repository import AnalysisRunRepository
from app.analytics.calculations import KPICalculations
import uuid

logger = get_logger(__name__)


class KPIService:
    """Service for calculating operational KPIs."""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = OperationalRecordRepository(db)
        self.analysis_repo = AnalysisRunRepository(db)
        self.calculations = KPICalculations()
    
    async def calculate_kpis(
        self,
        dataset_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        site: Optional[str] = None,
        department: Optional[str] = None,
        metrics: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Calculate KPIs for operational data.
        """
        try:
            logger.info(f"Calculating KPIs for dataset {dataset_id}")
            
            # Create analysis run
            analysis_run = self.analysis_repo.create({
                "dataset_id": dataset_id,
                "analysis_type": "kpi",
                "status": "running",
                "parameters": {
                    "start_date": start_date.isoformat() if start_date else None,
                    "end_date": end_date.isoformat() if end_date else None,
                    "site": site,
                    "department": department,
                    "metrics": metrics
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
                    "period_start": start_date,
                    "period_end": end_date,
                    "kpis": {},
                    "total_records": 0
                }
            
            # Convert to DataFrame for analysis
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
            
            # Calculate KPIs
            kpi_results = self._calculate_all_kpis(df, metrics)
            
            # Update analysis run
            self.analysis_repo.update_status(analysis_run.id, "completed")
            self.analysis_repo.update_results(analysis_run.id, {"kpi_results": kpi_results})
            
            logger.info(f"Successfully calculated KPIs for dataset {dataset_id}")
            
            return {
                "dataset_id": dataset_id,
                "period_start": start_date,
                "period_end": end_date,
                "kpis": kpi_results,
                "total_records": len(records)
            }
            
        except Exception as e:
            logger.error(f"KPI calculation failed: {str(e)}")
            self.analysis_repo.update_error(analysis_run.id, str(e))
            raise KPICalculationException(f"Failed to calculate KPIs: {str(e)}")
    
    def _calculate_all_kpis(self, df: pd.DataFrame, metrics: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Calculate all available KPIs or specific metrics.
        """
        if metrics is None:
            metrics = [
                "throughput",
                "plan_attainment",
                "error_rate",
                "productivity",
                "sla_achievement",
                "variance",
                "variance_percent"
            ]
        
        kpi_results = {}
        
        for metric in metrics:
            try:
                if metric == "throughput":
                    kpi_results[metric] = self._calculate_throughput_kpi(df)
                elif metric == "plan_attainment":
                    kpi_results[metric] = self._calculate_plan_attainment_kpi(df)
                elif metric == "error_rate":
                    kpi_results[metric] = self._calculate_error_rate_kpi(df)
                elif metric == "productivity":
                    kpi_results[metric] = self._calculate_productivity_kpi(df)
                elif metric == "sla_achievement":
                    kpi_results[metric] = self._calculate_sla_achievement_kpi(df)
                elif metric == "variance":
                    kpi_results[metric] = self._calculate_variance_kpi(df)
                elif metric == "variance_percent":
                    kpi_results[metric] = self._calculate_variance_percent_kpi(df)
            except Exception as e:
                logger.warning(f"Failed to calculate {metric}: {str(e)}")
                kpi_results[metric] = {"error": str(e)}
        
        return kpi_results
    
    def _calculate_throughput_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate throughput KPI with statistics."""
        valid_rows = df[df['processed_units'].notna() & df['labor_hours'].notna() & (df['labor_hours'] > 0)]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for throughput calculation"}
        
        throughput_values = []
        for _, row in valid_rows.iterrows():
            try:
                throughput = self.calculations.calculate_throughput(
                    row['processed_units'],
                    row['labor_hours']
                )
                throughput_values.append(throughput)
            except KPICalculationException:
                continue
        
        if not throughput_values:
            return {"value": None, "error": "Could not calculate any throughput values"}
        
        return {
            "value": sum(throughput_values) / len(throughput_values),
            "min": min(throughput_values),
            "max": max(throughput_values),
            "count": len(throughput_values),
            "unit": "units_per_hour"
        }
    
    def _calculate_plan_attainment_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate plan attainment KPI with statistics."""
        valid_rows = df[df['processed_units'].notna() & df['planned_units'].notna() & (df['planned_units'] > 0)]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for plan attainment calculation"}
        
        attainment_values = []
        for _, row in valid_rows.iterrows():
            try:
                attainment = self.calculations.calculate_plan_attainment(
                    row['processed_units'],
                    row['planned_units']
                )
                attainment_values.append(attainment)
            except KPICalculationException:
                continue
        
        if not attainment_values:
            return {"value": None, "error": "Could not calculate any plan attainment values"}
        
        return {
            "value": sum(attainment_values) / len(attainment_values),
            "min": min(attainment_values),
            "max": max(attainment_values),
            "count": len(attainment_values),
            "unit": "percent"
        }
    
    def _calculate_error_rate_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate error rate KPI with statistics."""
        valid_rows = df[df['errors'].notna() & df['processed_units'].notna() & (df['processed_units'] > 0)]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for error rate calculation"}
        
        error_rate_values = []
        for _, row in valid_rows.iterrows():
            try:
                error_rate = self.calculations.calculate_error_rate(
                    row['errors'],
                    row['processed_units']
                )
                error_rate_values.append(error_rate)
            except KPICalculationException:
                continue
        
        if not error_rate_values:
            return {"value": None, "error": "Could not calculate any error rate values"}
        
        return {
            "value": sum(error_rate_values) / len(error_rate_values),
            "min": min(error_rate_values),
            "max": max(error_rate_values),
            "count": len(error_rate_values),
            "unit": "percent"
        }
    
    def _calculate_productivity_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate productivity KPI with statistics."""
        valid_rows = df[df['processed_units'].notna() & df['labor_hours'].notna() & (df['labor_hours'] > 0)]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for productivity calculation"}
        
        productivity_values = []
        for _, row in valid_rows.iterrows():
            try:
                productivity = self.calculations.calculate_productivity(
                    row['processed_units'],
                    row['labor_hours']
                )
                productivity_values.append(productivity)
            except KPICalculationException:
                continue
        
        if not productivity_values:
            return {"value": None, "error": "Could not calculate any productivity values"}
        
        return {
            "value": sum(productivity_values) / len(productivity_values),
            "min": min(productivity_values),
            "max": max(productivity_values),
            "count": len(productivity_values),
            "unit": "units_per_hour"
        }
    
    def _calculate_sla_achievement_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate SLA achievement KPI with statistics."""
        # Simplified SLA calculation based on error rate vs target
        valid_rows = df[df['errors'].notna() & df['processed_units'].notna() & df['sla_target'].notna()]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for SLA achievement calculation"}
        
        sla_values = []
        for _, row in valid_rows.iterrows():
            try:
                error_rate = self.calculations.calculate_error_rate(
                    row['errors'],
                    row['processed_units']
                )
                sla_achievement = 100 - error_rate  # Simplified SLA calculation
                sla_values.append(sla_achievement)
            except KPICalculationException:
                continue
        
        if not sla_values:
            return {"value": None, "error": "Could not calculate any SLA achievement values"}
        
        return {
            "value": sum(sla_values) / len(sla_values),
            "min": min(sla_values),
            "max": max(sla_values),
            "count": len(sla_values),
            "unit": "percent"
        }
    
    def _calculate_variance_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate variance KPI with statistics."""
        valid_rows = df[df['processed_units'].notna() & df['planned_units'].notna()]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for variance calculation"}
        
        variance_values = []
        for _, row in valid_rows.iterrows():
            try:
                variance = self.calculations.calculate_variance(
                    row['processed_units'],
                    row['planned_units']
                )
                variance_values.append(variance)
            except KPICalculationException:
                continue
        
        if not variance_values:
            return {"value": None, "error": "Could not calculate any variance values"}
        
        return {
            "value": sum(variance_values) / len(variance_values),
            "min": min(variance_values),
            "max": max(variance_values),
            "count": len(variance_values),
            "unit": "units"
        }
    
    def _calculate_variance_percent_kpi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate variance percent KPI with statistics."""
        valid_rows = df[df['processed_units'].notna() & df['planned_units'].notna() & (df['planned_units'] > 0)]
        
        if valid_rows.empty:
            return {"value": None, "error": "No valid data for variance percent calculation"}
        
        variance_percent_values = []
        for _, row in valid_rows.iterrows():
            try:
                variance_percent = self.calculations.calculate_variance_percent(
                    row['processed_units'],
                    row['planned_units']
                )
                variance_percent_values.append(variance_percent)
            except KPICalculationException:
                continue
        
        if not variance_percent_values:
            return {"value": None, "error": "Could not calculate any variance percent values"}
        
        return {
            "value": sum(variance_percent_values) / len(variance_percent_values),
            "min": min(variance_percent_values),
            "max": max(variance_percent_values),
            "count": len(variance_percent_values),
            "unit": "percent"
        }
