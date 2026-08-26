import logging
import sys
from typing import Optional
from app.config import settings


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add custom fields if present
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id
        if hasattr(record, 'dataset_id'):
            log_data['dataset_id'] = record.dataset_id
        if hasattr(record, 'analysis_id'):
            log_data['analysis_id'] = record.analysis_id
        if hasattr(record, 'operation'):
            log_data['operation'] = record.operation
        if hasattr(record, 'duration_ms'):
            log_data['duration_ms'] = record.duration_ms
        if hasattr(record, 'records_processed'):
            log_data['records_processed'] = record.records_processed
        if hasattr(record, 'status'):
            log_data['status'] = record.status
        if hasattr(record, 'error_type'):
            log_data['error_type'] = record.error_type
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        import json
        return json.dumps(log_data)


def setup_logging(
    level: Optional[str] = None,
    log_format: str = "json"
) -> None:
    """Configure application logging."""
    log_level = level or settings.log_level
    
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    if log_format == "json":
        console_handler.setFormatter(JSONFormatter())
    else:
        console_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        )
    
    root_logger.addHandler(console_handler)
    
    # Set specific loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)
