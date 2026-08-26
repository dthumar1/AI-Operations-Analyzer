# AI Operations Analyzer - Project Information

## Project Overview

AI Operations Analyzer is an enterprise-grade operational analytics platform built with Python, FastAPI, PostgreSQL, and AI integration. It provides comprehensive KPI analysis, anomaly detection, and AI-assisted root cause analysis for operational data.

## Quick Reference

### Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Generate sample data
python scripts/generate_sample_data.py

# Run development server
uvicorn app.main:app --reload

# Run tests
pytest

# Run tests with coverage
pytest --cov=app --cov-report=html

# Code formatting
black app/

# Linting
flake8 app/

# Type checking
mypy app/
```

### Docker Commands

```bash
# Start all services
docker compose up --build

# Stop services
docker compose down

# View logs
docker compose logs -f web

# Run migrations in container
docker compose exec web alembic upgrade head

# Generate sample data in container
docker compose exec web python scripts/generate_sample_data.py
```

### Environment Variables

Key environment variables (see `.env.example`):

- `DATABASE_URL`: PostgreSQL connection string
- `LLM_API_KEY`: OpenAI API key for AI features
- `LLM_MODEL`: Model to use (default: gpt-4)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `ANOMALY_ZSCORE_THRESHOLD`: Z-score threshold for anomaly detection
- `ANOMALY_IQR_MULTIPLIER`: IQR multiplier for anomaly detection

### Project Structure

```
ai-operations-analyzer/
├── app/
│   ├── analytics/          # Statistical algorithms
│   ├── api/               # REST API endpoints
│   ├── core/              # Core utilities (logging, exceptions, security)
│   ├── database/          # Database session management
│   ├── models/            # SQLAlchemy models
│   ├── prompts/           # LLM system prompts
│   ├── providers/         # External service providers (LLM)
│   ├── repositories/      # Database access layer
│   ├── schemas/           # Pydantic models
│   ├── services/          # Business logic layer
│   ├── config.py          # Configuration management
│   └── main.py            # FastAPI application entry point
├── migrations/            # Alembic database migrations
├── tests/                 # Test suite
├── scripts/               # Utility scripts
├── sample_data/           # Sample operational data
└── requirements.txt       # Python dependencies
```

### Key Services

- **IngestionService**: CSV/JSON data upload and processing
- **ValidationService**: Data validation and schema checking
- **DataQualityService**: Quality assessment and reporting
- **KPIService**: KPI calculations and aggregation
- **TrendService**: Historical trend analysis
- **AnomalyService**: Statistical anomaly detection
- **RootCauseService**: Evidence-based root cause analysis
- **LLMService**: AI-powered insights and recommendations
- **ReportService**: Comprehensive report generation

### API Endpoints

Base URL: `http://localhost:8000/api/v1`

**Health:**
- `GET /health` - Health check
- `GET /ready` - Readiness check

**Datasets:**
- `POST /datasets` - Upload dataset
- `GET /datasets` - List datasets
- `GET /datasets/{id}` - Get dataset details
- `DELETE /datasets/{id}` - Delete dataset

**Analytics:**
- `POST /analytics/kpis` - Calculate KPIs
- `POST /analytics/trends` - Analyze trends
- `POST /analytics/anomalies` - Detect anomalies
- `POST /analytics/root-cause` - Root cause analysis
- `POST /analytics/summary` - AI summary

**Reports:**
- `POST /reports` - Generate report
- `GET /reports/summary` - Executive summary

### Database Models

- **Dataset**: Metadata for uploaded datasets
- **OperationalRecord**: Individual operational data points
- **AnalysisRun**: Analysis execution tracking
- **KPIResult**: Calculated KPI values
- **Anomaly**: Detected anomalies with context
- **RootCauseResult**: AI-enhanced root cause analysis
- **Report**: Generated analysis reports

### KPI Formulas

- **Throughput**: Processed Units / Labor Hours
- **Plan Attainment**: (Processed Units / Planned Units) × 100
- **Error Rate**: (Errors / Processed Units) × 100
- **Productivity**: Completed Work / Labor Hours
- **SLA Achievement**: (Successful Events / Total Events) × 100
- **Variance**: Actual - Planned
- **Variance %**: ((Actual - Planned) / Planned) × 100

### Anomaly Detection Methods

- **Z-Score**: Statistical deviation from mean
- **IQR**: Interquartile range method
- **Rolling Average**: Time-series based detection

### Severity Levels

- **LOW**: Minor deviation
- **MEDIUM**: Moderate deviation
- **HIGH**: Significant deviation
- **CRITICAL**: Severe deviation requiring immediate attention

## Testing Strategy

### Test Categories

- **Unit Tests**: Individual component testing
- **Integration Tests**: Service interaction testing
- **API Tests**: Endpoint functionality testing

### Test Coverage

Focus areas:
- KPI calculation accuracy
- Anomaly detection algorithms
- Data validation logic
- API contract compliance
- Error handling
- Edge cases

## Troubleshooting

### Common Issues

**Database Connection Issues:**
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database exists: `createdb operations_analyzer`

**Migration Errors:**
- Check Alembic configuration
- Verify database connection
- Run `alembic current` to check migration status

**Import Errors:**
- Ensure virtual environment is activated
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python version (3.12+)

**Docker Issues:**
- Check Docker daemon is running
- Verify port availability (8000, 5432, 6379)
- Review container logs: `docker compose logs`

### Performance Optimization

- Use database indexes for frequent queries
- Implement caching for repeated calculations
- Consider background jobs for large datasets
- Monitor query performance with EXPLAIN ANALYZE

## Development Guidelines

### Code Style

- Follow PEP 8 guidelines
- Use type hints for function signatures
- Write docstrings for complex functions
- Keep functions focused and small
- Use meaningful variable names

### Error Handling

- Use custom exceptions from `app.core.exceptions`
- Provide meaningful error messages
- Log errors with context
- Handle edge cases gracefully
- Never expose sensitive information in errors

### Testing

- Write tests for new features
- Maintain test coverage above 80%
- Mock external dependencies (LLM, database)
- Test both success and failure paths
- Use descriptive test names

### Security

- Never commit API keys or secrets
- Validate all user inputs
- Use parameterized queries
- Implement proper authentication in production
- Regular dependency updates

## CI/CD Pipeline

The GitHub Actions workflow includes:

1. **Code Quality**: Linting with flake8, formatting with black
2. **Type Checking**: Static type analysis with mypy
3. **Testing**: Automated test execution with coverage
4. **Security**: Dependency scanning and secret detection
5. **Build**: Docker image building and testing

## Production Deployment Checklist

- [ ] Set strong database passwords
- [ ] Configure production DATABASE_URL
- [ ] Set up LLM API keys with proper permissions
- [ ] Enable HTTPS/TLS
- [ ] Configure proper CORS settings
- [ ] Set up monitoring and alerting
- [ ] Configure log aggregation
- [ ] Implement backup strategy
- [ ] Set up secrets management
- [ ] Configure resource limits
- [ ] Enable health checks
- [ ] Set up auto-scaling policies
- [ ] Configure CDN for static assets
- [ ] Set up error tracking (Sentry)
- [ ] Implement rate limiting
- [ ] Configure proper authentication

## Contact and Support

For project-specific questions or issues, refer to the main README.md file or open an issue in the GitHub repository.
