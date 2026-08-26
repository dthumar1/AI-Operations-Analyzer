from typing import Optional
from app.core.exceptions import KPICalculationException


class KPICalculations:
    """Reusable KPI calculation engine."""
    
    @staticmethod
    def calculate_throughput(units: float, labor_hours: float) -> float:
        """
        Calculate throughput: Processed Units / Labor Hours
        """
        if labor_hours == 0:
            raise KPICalculationException("Cannot calculate throughput: labor_hours cannot be zero")
        if units < 0 or labor_hours < 0:
            raise KPICalculationException("Cannot calculate throughput: values cannot be negative")
        
        return units / labor_hours
    
    @staticmethod
    def calculate_plan_attainment(actual: float, planned: float) -> float:
        """
        Calculate plan attainment: (Actual / Planned) × 100
        """
        if planned == 0:
            raise KPICalculationException("Cannot calculate plan attainment: planned cannot be zero")
        if actual < 0 or planned < 0:
            raise KPICalculationException("Cannot calculate plan attainment: values cannot be negative")
        
        return (actual / planned) * 100
    
    @staticmethod
    def calculate_error_rate(errors: int, processed_units: float) -> float:
        """
        Calculate error rate: (Errors / Processed Units) × 100
        """
        if processed_units == 0:
            raise KPICalculationException("Cannot calculate error rate: processed_units cannot be zero")
        if errors < 0 or processed_units < 0:
            raise KPICalculationException("Cannot calculate error rate: values cannot be negative")
        
        return (errors / processed_units) * 100
    
    @staticmethod
    def calculate_productivity(completed_work: float, labor_hours: float) -> float:
        """
        Calculate productivity: Completed Work / Labor Hours
        """
        if labor_hours == 0:
            raise KPICalculationException("Cannot calculate productivity: labor_hours cannot be zero")
        if completed_work < 0 or labor_hours < 0:
            raise KPICalculationException("Cannot calculate productivity: values cannot be negative")
        
        return completed_work / labor_hours
    
    @staticmethod
    def calculate_sla_achievement(successful_events: int, total_events: int) -> float:
        """
        Calculate SLA achievement: (Successful Events / Total Events) × 100
        """
        if total_events == 0:
            raise KPICalculationException("Cannot calculate SLA achievement: total_events cannot be zero")
        if successful_events < 0 or total_events < 0:
            raise KPICalculationException("Cannot calculate SLA achievement: values cannot be negative")
        
        return (successful_events / total_events) * 100
    
    @staticmethod
    def calculate_variance(actual: float, planned: float) -> float:
        """
        Calculate variance: Actual - Planned
        """
        if actual < 0 or planned < 0:
            raise KPICalculationException("Cannot calculate variance: values cannot be negative")
        
        return actual - planned
    
    @staticmethod
    def calculate_variance_percent(actual: float, planned: float) -> float:
        """
        Calculate variance percent: ((Actual - Planned) / Planned) × 100
        """
        if planned == 0:
            raise KPICalculationException("Cannot calculate variance percent: planned cannot be zero")
        if actual < 0 or planned < 0:
            raise KPICalculationException("Cannot calculate variance percent: values cannot be negative")
        
        return ((actual - planned) / planned) * 100
    
    @staticmethod
    def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
        """
        Safe division that returns default value if denominator is zero.
        """
        if denominator == 0:
            return default
        return numerator / denominator
