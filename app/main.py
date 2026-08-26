from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import health, datasets, analytics, reports
from app.core.logging import setup_logging
from app.config import settings

# Setup logging
setup_logging()

# Create FastAPI application
app = FastAPI(
    title="AI Operations Analyzer",
    description="Intelligent operations analytics platform for KPI analysis, anomaly detection, and AI-assisted root cause analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(datasets.router, prefix="/api/v1", tags=["Datasets"])
app.include_router(analytics.router, prefix="/api/v1", tags=["Analytics"])
app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "AI Operations Analyzer",
        "version": "1.0.0",
        "status": "operational",
        "documentation": "/docs"
    }


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    from app.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info("AI Operations Analyzer starting up...")
    logger.info(f"Environment: {settings.app_env}")
    logger.info(f"Database configured: {bool(settings.database_url)}")
    logger.info(f"LLM service enabled: {bool(settings.llm_api_key)}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    from app.core.logging import get_logger
    logger = get_logger(__name__)
    logger.info("AI Operations Analyzer shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
