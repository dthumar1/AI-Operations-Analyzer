import pandas as pd
import numpy as np
from typing import Dict, Any, List
from app.core.logging import get_logger

logger = get_logger(__name__)


class DataQualityService:
    """Service for assessing data quality and generating quality reports."""
    
    def calculate_quality_score(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate overall data quality score and detailed metrics.
        """
        total_rows = len(df)
        if total_rows == 0:
            return {
                "quality_score": 0.0,
                "missing_values": 0,
                "duplicates": 0,
                "invalid_records": 0,
                "warnings": ["Empty dataset"]
            }
        
        # Calculate various quality metrics
        missing_values = self._count_missing_values(df)
        duplicates = self._count_duplicates(df)
        invalid_records = self._count_invalid_records(df)
        outliers = self._count_outliers(df)
        
        # Calculate quality score (0-100)
        quality_score = self._calculate_quality_score(
            total_rows, missing_values, duplicates, invalid_records, outliers
        )
        
        # Generate warnings
        warnings = self._generate_warnings(
            total_rows, missing_values, duplicates, invalid_records, outliers
        )
        
        return {
            "quality_score": round(quality_score, 2),
            "total_rows": total_rows,
            "missing_values": missing_values,
            "duplicates": duplicates,
            "invalid_records": invalid_records,
            "outliers": outliers,
            "completeness": round((1 - missing_values / (total_rows * len(df.columns))) * 100, 2),
            "uniqueness": round((1 - duplicates / total_rows) * 100, 2),
            "validity": round((1 - invalid_records / total_rows) * 100, 2),
            "warnings": warnings
        }
    
    def _count_missing_values(self, df: pd.DataFrame) -> int:
        """Count total missing values in dataframe."""
        return df.isnull().sum().sum()
    
    def _count_duplicates(self, df: pd.DataFrame) -> int:
        """Count duplicate rows."""
        return df.duplicated().sum()
    
    def _count_invalid_records(self, df: pd.DataFrame) -> int:
        """Count records with invalid data."""
        invalid_count = 0
        
        # Check for negative values where inappropriate
        numeric_columns = ['processed_units', 'planned_units', 'labor_hours', 'errors', 'sla_target']
        for col in numeric_columns:
            if col in df.columns:
                invalid_count += (df[col] < 0).sum()
        
        # Check for zero values where inappropriate
        if 'labor_hours' in df.columns:
            invalid_count += (df['labor_hours'] == 0).sum()
        
        # Check for future timestamps
        if 'timestamp' in df.columns:
            current_time = pd.Timestamp.now()
            invalid_count += (df['timestamp'] > current_time).sum()
        
        return invalid_count
    
    def _count_outliers(self, df: pd.DataFrame) -> int:
        """Count outliers using IQR method."""
        outlier_count = 0
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if col in df.columns and df[col].notna().sum() > 0:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                if IQR > 0:
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
                    outlier_count += outliers
        
        return outlier_count
    
    def _calculate_quality_score(
        self,
        total_rows: int,
        missing_values: int,
        duplicates: int,
        invalid_records: int,
        outliers: int
    ) -> float:
        """
        Calculate overall quality score (0-100).
        """
        if total_rows == 0:
            return 0.0
        
        total_cells = total_rows * 8  # Approximate number of important columns
        
        # Weighted scoring
        completeness_score = max(0, 100 - (missing_values / total_cells * 100))
        uniqueness_score = max(0, 100 - (duplicates / total_rows * 100))
        validity_score = max(0, 100 - (invalid_records / total_rows * 100))
        outlier_score = max(0, 100 - (outliers / total_rows * 50))  # More lenient on outliers
        
        # Weighted average
        weights = {
            "completeness": 0.35,
            "uniqueness": 0.25,
            "validity": 0.30,
            "outlier": 0.10
        }
        
        quality_score = (
            completeness_score * weights["completeness"] +
            uniqueness_score * weights["uniqueness"] +
            validity_score * weights["validity"] +
            outlier_score * weights["outlier"]
        )
        
        return quality_score
    
    def _generate_warnings(
        self,
        total_rows: int,
        missing_values: int,
        duplicates: int,
        invalid_records: int,
        outliers: int
    ) -> List[str]:
        """Generate warning messages based on quality metrics."""
        warnings = []
        
        if total_rows == 0:
            warnings.append("Dataset is empty")
            return warnings
        
        missing_percent = (missing_values / (total_rows * 8)) * 100
        if missing_percent > 10:
            warnings.append(f"High missing value rate: {missing_percent:.1f}%")
        
        duplicate_percent = (duplicates / total_rows) * 100
        if duplicate_percent > 5:
            warnings.append(f"High duplicate rate: {duplicate_percent:.1f}%")
        
        invalid_percent = (invalid_records / total_rows) * 100
        if invalid_percent > 5:
            warnings.append(f"High invalid record rate: {invalid_percent:.1f}%")
        
        outlier_percent = (outliers / total_rows) * 100
        if outlier_percent > 10:
            warnings.append(f"High outlier rate: {outlier_percent:.1f}%")
        
        return warnings
    
    def get_column_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Get detailed statistics for each column.
        """
        column_stats = {}
        
        for column in df.columns:
            col_data = df[column]
            stats = {
                "dtype": str(col_data.dtype),
                "count": col_data.count(),
                "missing": col_data.isnull().sum(),
                "unique": col_data.nunique()
            }
            
            if pd.api.types.is_numeric_dtype(col_data):
                stats.update({
                    "mean": col_data.mean(),
                    "median": col_data.median(),
                    "std": col_data.std(),
                    "min": col_data.min(),
                    "max": col_data.max()
                })
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                stats.update({
                    "min": col_data.min(),
                    "max": col_data.max()
                })
            else:
                # Categorical data
                value_counts = col_data.value_counts()
                stats.update({
                    "most_common": value_counts.index[0] if len(value_counts) > 0 else None,
                    "most_common_count": value_counts.iloc[0] if len(value_counts) > 0 else 0
                })
            
            column_stats[column] = stats
        
        return column_stats
