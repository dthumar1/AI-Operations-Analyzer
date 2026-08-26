from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str
    llm_api_key: Optional[str] = None
    llm_model: str = "gpt-4"
    log_level: str = "INFO"
    
    anomaly_zscore_threshold: float = 3.0
    anomaly_iqr_multiplier: float = 1.5
    
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
