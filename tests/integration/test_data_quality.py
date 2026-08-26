import pytest
import pandas as pd
import numpy as np
from app.services.data_quality_service import DataQualityService


class TestDataQualityService:
    """Test data quality assessment service."""
    
    def test_calculate_quality_score_perfect_data(self):
        """Test quality score calculation with perfect data."""
        service = DataQualityService()
        perfect_data = pd.DataFrame({
            'timestamp': pd.date_range('2026-08-25', periods=100, freq='H'),
            'site': ['SITE-01'] * 100,
            'department': ['Outbound'] * 100,
            'processed_units': np.random.uniform(800, 1200, 100),
            'planned_units': np.random.uniform(900, 1300, 100),
            'labor_hours': np.random.uniform(7, 9, 100),
            'errors': np.random.randint(0, 20, 100),
            'sla_target': [95.0] * 100
        })
        
        quality_report = service.calculate_quality_score(perfect_data)
        assert quality_report['quality_score'] > 90.0
        assert quality_report['missing_values'] == 0
        assert quality_report['duplicates'] == 0
    
    def test_calculate_quality_score_with_missing_values(self):
        """Test quality score calculation with missing values."""
        service = DataQualityService()
        data_with_missing = pd.DataFrame({
            'timestamp': pd.date_range('2026-08-25', periods=100, freq='H'),
            'site': ['SITE-01'] * 100,
            'department': ['Outbound'] * 100,
            'processed_units': np.random.uniform(800, 1200, 100),
            'planned_units': np.random.uniform(900, 1300, 100),
            'labor_hours': np.random.uniform(7, 9, 100),
            'errors': np.random.randint(0, 20, 100),
            'sla_target': [95.0] * 100
        })
        
        # Add some missing values
        data_with_missing.loc[10:15, 'processed_units'] = None
        data_with_missing.loc[20:25, 'labor_hours'] = None
        
        quality_report = service.calculate_quality_score(data_with_missing)
        assert quality_report['missing_values'] > 0
        assert quality_report['quality_score'] < 100.0
    
    def test_calculate_quality_score_with_duplicates(self):
        """Test quality score calculation with duplicates."""
        service = DataQualityService()
        data_with_duplicates = pd.DataFrame({
            'timestamp': pd.date_range('2026-08-25', periods=100, freq='H'),
            'site': ['SITE-01'] * 100,
            'department': ['Outbound'] * 100,
            'processed_units': np.random.uniform(800, 1200, 100),
            'planned_units': np.random.uniform(900, 1300, 100),
            'labor_hours': np.random.uniform(7, 9, 100),
            'errors': np.random.randint(0, 20, 100),
            'sla_target': [95.0] * 100
        })
        
        # Add duplicates
        data_with_duplicates = pd.concat([data_with_duplicates, data_with_duplicates.iloc[0:5]])
        
        quality_report = service.calculate_quality_score(data_with_duplicates)
        assert quality_report['duplicates'] > 0
        assert quality_report['quality_score'] < 100.0
    
    def test_count_missing_values(self):
        """Test missing value counting."""
        service = DataQualityService()
        data = pd.DataFrame({
            'col1': [1, 2, None, 4],
            'col2': [None, 2, 3, 4],
            'col3': [1, 2, 3, 4]
        })
        
        missing_count = service._count_missing_values(data)
        assert missing_count == 2
    
    def test_count_duplicates(self):
        """Test duplicate counting."""
        service = DataQualityService()
        data = pd.DataFrame({
            'col1': [1, 2, 2, 4],
            'col2': [5, 6, 6, 8]
        })
        
        duplicate_count = service._count_duplicates(data)
        assert duplicate_count == 1
    
    def test_count_invalid_records(self):
        """Test invalid record counting."""
        service = DataQualityService()
        data = pd.DataFrame({
            'processed_units': [1000.0, -500.0, 800.0],  # Negative value
            'planned_units': [1100.0, 600.0, 900.0],
            'labor_hours': [8.0, 4.0, 0.0],  # Zero value
            'errors': [5, 10, 15]
        })
        
        invalid_count = service._count_invalid_records(data)
        assert invalid_count > 0
    
    def test_count_outliers(self):
        """Test outlier counting."""
        service = DataQualityService()
        data = pd.DataFrame({
            'values': [10, 12, 11, 13, 100, 9, 14, 11]  # 100 is an outlier
        })
        
        outlier_count = service._count_outliers(data)
        assert outlier_count > 0
    
    def test_get_column_statistics(self):
        """Test column statistics generation."""
        service = DataQualityService()
        data = pd.DataFrame({
            'numeric_col': [10, 20, 30, 40, 50],
            'text_col': ['A', 'B', 'A', 'C', 'B']
        })
        
        stats = service.get_column_statistics(data)
        assert 'numeric_col' in stats
        assert 'text_col' in stats
        assert stats['numeric_col']['mean'] == 30.0
        assert stats['text_col']['most_common'] == 'A'
    
    def test_generate_warnings(self):
        """Test warning generation."""
        service = DataQualityService()
        warnings = service._generate_warnings(
            total_rows=100,
            missing_values=20,
            duplicates=10,
            invalid_records=5,
            outliers=15
        )
        
        assert len(warnings) > 0
        assert any('missing' in w.lower() for w in warnings)
