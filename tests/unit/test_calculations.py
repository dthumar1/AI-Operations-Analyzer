import pytest
import numpy as np
from app.analytics.calculations import KPICalculations
from app.core.exceptions import KPICalculationException


class TestKPICalculations:
    """Test KPI calculation engine."""
    
    def test_calculate_throughput_normal(self):
        """Test throughput calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_throughput(1000.0, 8.0)
        assert result == 125.0
    
    def test_calculate_throughput_zero_labor(self):
        """Test throughput calculation with zero labor hours."""
        calculator = KPICalculations()
        with pytest.raises(KPICalculationException):
            calculator.calculate_throughput(1000.0, 0.0)
    
    def test_calculate_throughput_negative_values(self):
        """Test throughput calculation with negative values."""
        calculator = KPICalculations()
        with pytest.raises(KPICalculationException):
            calculator.calculate_throughput(-100.0, 8.0)
    
    def test_calculate_plan_attainment_normal(self):
        """Test plan attainment calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_plan_attainment(950.0, 1000.0)
        assert result == 95.0
    
    def test_calculate_plan_attainment_zero_planned(self):
        """Test plan attainment calculation with zero planned units."""
        calculator = KPICalculations()
        with pytest.raises(KPICalculationException):
            calculator.calculate_plan_attainment(950.0, 0.0)
    
    def test_calculate_error_rate_normal(self):
        """Test error rate calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_error_rate(25, 1000.0)
        assert result == 2.5
    
    def test_calculate_error_rate_zero_processed(self):
        """Test error rate calculation with zero processed units."""
        calculator = KPICalculations()
        with pytest.raises(KPICalculationException):
            calculator.calculate_error_rate(25, 0.0)
    
    def test_calculate_productivity_normal(self):
        """Test productivity calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_productivity(800.0, 8.0)
        assert result == 100.0
    
    def test_calculate_sla_achievement_normal(self):
        """Test SLA achievement calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_sla_achievement(950, 1000)
        assert result == 95.0
    
    def test_calculate_variance_normal(self):
        """Test variance calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_variance(1050.0, 1000.0)
        assert result == 50.0
    
    def test_calculate_variance_percent_normal(self):
        """Test variance percent calculation with normal values."""
        calculator = KPICalculations()
        result = calculator.calculate_variance_percent(1050.0, 1000.0)
        assert result == 5.0
    
    def test_safe_divide_normal(self):
        """Test safe division with normal values."""
        calculator = KPICalculations()
        result = calculator.safe_divide(100.0, 20.0)
        assert result == 5.0
    
    def test_safe_divide_zero_denominator(self):
        """Test safe division with zero denominator."""
        calculator = KPICalculations()
        result = calculator.safe_divide(100.0, 0.0, default=0.0)
        assert result == 0.0
