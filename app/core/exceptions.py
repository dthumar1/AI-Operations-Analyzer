from typing import Optional, Any


class OperationsAnalyzerException(Exception):
    """Base exception for operations analyzer."""
    
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class DataValidationException(OperationsAnalyzerException):
    """Raised when data validation fails."""
    pass


class DataIngestionException(OperationsAnalyzerException):
    """Raised when data ingestion fails."""
    pass


class KPICalculationException(OperationsAnalyzerException):
    """Raised when KPI calculation fails."""
    pass


class AnomalyDetectionException(OperationsAnalyzerException):
    """Raised when anomaly detection fails."""
    pass


class LLMServiceException(OperationsAnalyzerException):
    """Raised when LLM service fails."""
    pass


class DatabaseException(OperationsAnalyzerException):
    """Raised when database operations fail."""
    pass


class ResourceNotFoundException(OperationsAnalyzerException):
    """Raised when a requested resource is not found."""
    pass
