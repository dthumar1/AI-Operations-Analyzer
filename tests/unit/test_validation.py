import pytest
import pandas as pd
from app.services.validation_service import ValidationService
from app.core.exceptions import DataValidationException


class TestValidationService:
    """Test data validation service."""
    
    def test_validate_dataframe_valid(self):
        """Test validation of valid dataframe."""
        validator = ValidationService()
        valid_data = pd.DataFrame({
            'timestamp': ['2026-08-25T10:00:00Z', '2026-08-25T11:00:00Z'],
            'site': ['SITE-01', 'SITE-02'],
            'department': ['Outbound', 'Inbound'],
            'processed_units': [1000.0, 1200.0],
            'planned_units': [1100.0, 1300.0],
            'labor_hours': [8.0, 9.0],
            'errors': [5, 8],
            'sla_target': [95.0, 95.0]
        })
        
        is_valid, errors = validator.validate_dataframe(valid_data)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_dataframe_missing_columns(self):
        """Test validation with missing required columns."""
        validator = ValidationService()
        invalid_data = pd.DataFrame({
            'timestamp': ['2026-08-25T10:00:00Z'],
            'site': ['SITE-01']
            # Missing other required columns
        })
        
        is_valid, errors = validator.validate_dataframe(invalid_data)
        assert is_valid is False
        assert len(errors) > 0
        assert any(e['type'] == 'missing_columns' for e in errors)
    
    def test_validate_dataframe_empty(self):
        """Test validation of empty dataframe."""
        validator = ValidationService()
        empty_data = pd.DataFrame()
        
        is_valid, errors = validator.validate_dataframe(empty_data)
        assert is_valid is False
        assert any(e['type'] == 'empty_data' for e in errors)
    
    def test_validate_timestamp_invalid(self):
        """Test validation of invalid timestamp."""
        validator = ValidationService()
        data = pd.DataFrame({
            'timestamp': ['invalid-timestamp'],
            'site': ['SITE-01'],
            'department': ['Outbound'],
            'processed_units': [1000.0],
            'planned_units': [1100.0],
            'labor_hours': [8.0],
            'errors': [5],
            'sla_target': [95.0]
        })
        
        is_valid, errors = validator.validate_dataframe(data)
        assert is_valid is False
        assert any(e['type'] == 'invalid_format' for e in errors)
    
    def test_validate_negative_numeric_values(self):
        """Test validation of negative numeric values."""
        validator = ValidationService()
        data = pd.DataFrame({
            'timestamp': ['2026-08-25T10:00:00Z'],
            'site': ['SITE-01'],
            'department': ['Outbound'],
            'processed_units': [-100.0],  # Negative value
            'planned_units': [1100.0],
            'labor_hours': [8.0],
            'errors': [5],
            'sla_target': [95.0]
        })
        
        is_valid, errors = validator.validate_dataframe(data)
        # Should have validation error but not critical
        assert any(e['type'] == 'invalid_range' for e in errors)
    
    def test_check_duplicates(self):
        """Test duplicate detection."""
        validator = ValidationService()
        data = pd.DataFrame({
            'timestamp': ['2026-08-25T10:00:00Z', '2026-08-25T10:00:00Z'],
            'site': ['SITE-01', 'SITE-01'],
            'department': ['Outbound', 'Outbound'],
            'processed_units': [1000.0, 1000.0],
            'planned_units': [1100.0, 1100.0],
            'labor_hours': [8.0, 8.0],
            'errors': [5, 5],
            'sla_target': [95.0, 95.0]
        })
        
        duplicate_count = validator.check_duplicates(data)
        assert duplicate_count > 0
    
    def test_check_missing_values(self):
        """Test missing value detection."""
        validator = ValidationService()
        data = pd.DataFrame({
            'timestamp': ['2026-08-25T10:00:00Z', None],
            'site': ['SITE-01', 'SITE-02'],
            'department': ['Outbound', 'Inbound'],
            'processed_units': [1000.0, None],
            'planned_units': [1100.0, 1300.0],
            'labor_hours': [8.0, 9.0],
            'errors': [5, 8],
            'sla_target': [95.0, 95.0]
        })
        
        missing_counts = validator.check_missing_values(data)
        assert 'timestamp' in missing_counts
        assert 'processed_units' in missing_counts
    
    def test_validate_file_type_csv(self):
        """Test CSV file type validation."""
        validator = ValidationService()
        assert validator.validate_file_type("data.csv") is True
        assert validator.validate_file_type("data.CSV") is True
    
    def test_validate_file_type_json(self):
        """Test JSON file type validation."""
        validator = ValidationService()
        assert validator.validate_file_type("data.json") is True
        assert validator.validate_file_type("data.JSON") is True
    
    def test_validate_file_type_invalid(self):
        """Test invalid file type validation."""
        validator = ValidationService()
        assert validator.validate_file_type("data.txt") is False
        assert validator.validate_file_type("data.xlsx") is False
