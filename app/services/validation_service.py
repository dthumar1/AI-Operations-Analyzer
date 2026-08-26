import pandas as pd
from typing import List, Dict, Any, Tuple
from datetime import datetime
from app.core.exceptions import DataValidationException
from app.core.logging import get_logger

logger = get_logger(__name__)


class ValidationService:
    """Data validation service for operational datasets."""
    
    REQUIRED_COLUMNS = [
        "timestamp",
        "site",
        "department",
        "processed_units",
        "planned_units",
        "labor_hours",
        "errors",
        "sla_target"
    ]
    
    NUMERIC_COLUMNS = [
        "processed_units",
        "planned_units",
        "labor_hours",
        "errors",
        "sla_target"
    ]
    
    def __init__(self):
        self.validation_rules = {
            "timestamp": self._validate_timestamp,
            "site": self._validate_site,
            "department": self._validate_department,
            "processed_units": self._validate_numeric_non_negative,
            "planned_units": self._validate_numeric_non_negative,
            "labor_hours": self._validate_numeric_positive,
            "errors": self._validate_numeric_non_negative,
            "sla_target": self._validate_numeric_positive
        }
    
    def validate_dataframe(self, df: pd.DataFrame) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Validate entire dataframe against business rules.
        
        Returns: (is_valid, validation_errors)
        """
        validation_errors = []
        
        # Check required columns
        missing_columns = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_columns:
            validation_errors.append({
                "type": "missing_columns",
                "message": f"Missing required columns: {missing_columns}",
                "severity": "critical"
            })
            return False, validation_errors
        
        # Check for empty dataframe
        if df.empty:
            validation_errors.append({
                "type": "empty_data",
                "message": "DataFrame is empty",
                "severity": "critical"
            })
            return False, validation_errors
        
        # Validate each row
        for idx, row in df.iterrows():
            row_errors = self._validate_row(row, idx)
            validation_errors.extend(row_errors)
        
        is_valid = len([e for e in validation_errors if e["severity"] == "critical"]) == 0
        return is_valid, validation_errors
    
    def _validate_row(self, row: pd.Series, row_index: int) -> List[Dict[str, Any]]:
        """Validate a single row."""
        errors = []
        
        for column, validator in self.validation_rules.items():
            try:
                value = row.get(column)
                error = validator(value, column, row_index)
                if error:
                    errors.append(error)
            except Exception as e:
                errors.append({
                    "type": "validation_error",
                    "column": column,
                    "row": row_index,
                    "message": f"Validation error: {str(e)}",
                    "severity": "medium"
                })
        
        return errors
    
    def _validate_timestamp(self, value: Any, column: str, row_index: int) -> Dict[str, Any]:
        """Validate timestamp field."""
        if pd.isna(value):
            return {
                "type": "missing_value",
                "column": column,
                "row": row_index,
                "message": "Timestamp is missing",
                "severity": "critical"
            }
        
        try:
            if isinstance(value, str):
                datetime.fromisoformat(value.replace('Z', '+00:00'))
            elif not isinstance(value, (datetime, pd.Timestamp)):
                return {
                    "type": "invalid_format",
                    "column": column,
                    "row": row_index,
                    "message": "Invalid timestamp format",
                    "severity": "critical"
                }
        except Exception:
            return {
                "type": "invalid_format",
                "column": column,
                "row": row_index,
                "message": "Invalid timestamp format",
                "severity": "critical"
            }
        
        return None
    
    def _validate_site(self, value: Any, column: str, row_index: int) -> Dict[str, Any]:
        """Validate site field."""
        if pd.isna(value) or not str(value).strip():
            return {
                "type": "missing_value",
                "column": column,
                "row": row_index,
                "message": "Site is missing or empty",
                "severity": "critical"
            }
        return None
    
    def _validate_department(self, value: Any, column: str, row_index: int) -> Dict[str, Any]:
        """Validate department field."""
        if pd.isna(value) or not str(value).strip():
            return {
                "type": "missing_value",
                "column": column,
                "row": row_index,
                "message": "Department is missing or empty",
                "severity": "critical"
            }
        return None
    
    def _validate_numeric_non_negative(self, value: Any, column: str, row_index: int) -> Dict[str, Any]:
        """Validate numeric field that should be non-negative."""
        if pd.isna(value):
            return None  # Allow missing values for numeric fields
        
        try:
            num_value = float(value)
            if num_value < 0:
                return {
                    "type": "invalid_range",
                    "column": column,
                    "row": row_index,
                    "message": f"Value {num_value} is negative, should be non-negative",
                    "severity": "medium"
                }
        except (ValueError, TypeError):
            return {
                "type": "invalid_type",
                "column": column,
                "row": row_index,
                "message": f"Value {value} is not a valid number",
                "severity": "medium"
            }
        
        return None
    
    def _validate_numeric_positive(self, value: Any, column: str, row_index: int) -> Dict[str, Any]:
        """Validate numeric field that should be positive."""
        if pd.isna(value):
            return None  # Allow missing values for numeric fields
        
        try:
            num_value = float(value)
            if num_value <= 0:
                return {
                    "type": "invalid_range",
                    "column": column,
                    "row": row_index,
                    "message": f"Value {num_value} is not positive",
                    "severity": "medium"
                }
        except (ValueError, TypeError):
            return {
                "type": "invalid_type",
                "column": column,
                "row": row_index,
                "message": f"Value {value} is not a valid number",
                "severity": "medium"
            }
        
        return None
    
    def check_duplicates(self, df: pd.DataFrame) -> int:
        """Check for duplicate records."""
        duplicate_count = df.duplicated().sum()
        return duplicate_count
    
    def check_missing_values(self, df: pd.DataFrame) -> Dict[str, int]:
        """Check for missing values by column."""
        missing_counts = df.isnull().sum()
        return {col: int(count) for col, count in missing_counts.items() if count > 0}
    
    def validate_file_type(self, file_name: str) -> bool:
        """Validate file type is supported."""
        allowed_extensions = ['.csv', '.json']
        return any(file_name.lower().endswith(ext) for ext in allowed_extensions)
