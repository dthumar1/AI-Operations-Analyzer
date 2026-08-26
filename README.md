# AI Operations Analyzer

An intelligent operations analytics platform that ingests operational datasets, calculates KPIs, detects abnormal behavior, identifies potential causes, and generates AI-assisted explanations and recommendations.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Data Processing Workflow](#data-processing-workflow)
- [KPI Calculations](#kpi-calculations)
- [Anomaly Detection Methods](#anomaly-detection-methods)
- [Root Cause Analysis Workflow](#root-cause-analysis-workflow)
- [AI Integration](#ai-integration)
- [API Endpoints](#api-endpoints)
- [Database Design](#database-design)
- [Sample Dataset](#sample-dataset)
- [Local Setup](#local-setup)
- [Docker Instructions](#docker-instructions)
- [Testing](#testing)
- [Example API Calls](#example-api-calls)
- [Error Handling](#error-handling)
- [Logging](#logging)
- [Security](#security)
- [Production Considerations](#production-considerations)
- [Future Improvements](#future-improvements)
- [License](#license)

## 🎯 Project Overview

AI Operations Analyzer is a production-style enterprise analytics platform designed to help organizations:

- **Monitor Operational Performance**: Track key performance indicators across facilities, departments, and time periods
- **Detect Anomalies**: Identify unusual patterns and performance deviations using statistical methods
- **Understand Root Causes**: Analyze related metrics to determine why anomalies occur
- **Get AI-Powered Insights**: Receive intelligent explanations and recommendations for operational improvements
- **Make Data-Driven Decisions**: Base operational decisions on comprehensive analytics rather than intuition

## 🔍 Business Problem

Organizations struggle with:

- **Data Silos**: Operational data scattered across systems making holistic analysis difficult
- **Manual Analysis**: Time-consuming manual calculations and spreadsheet-based analysis
- **Reactive Problem Solving**: Identifying issues only after they impact operations
- **Lack of Context**: Understanding performance metrics without understanding contributing factors
- **Generic Recommendations**: One-size-fits-all solutions that don't address specific operational contexts

AI Operations Analyzer addresses these challenges by providing automated, intelligent analysis of operational data.

## ✨ Features

### Core Capabilities

- **Multi-Format Data Ingestion**: Support for CSV and JSON operational datasets
- **Automated Data Validation**: Schema validation, data type checking, and quality assessment
- **Data Cleaning**: Normalization, duplicate removal, and outlier handling
- **KPI Engine**: Pre-built operational KPI calculations with configurable formulas
- **Trend Analysis**: Historical performance tracking with moving averages and trend direction
- **Anomaly Detection**: Multiple statistical methods (Z-score, IQR, rolling average)
- **Root Cause Analysis**: Evidence-based analysis of operational anomalies
- **AI-Powered Insights**: LLM-generated explanations and recommendations
- **Comprehensive Reporting**: Executive summaries and detailed operational reports
- **RESTful API**: Versioned, documented APIs for all functionality
- **Automated Testing**: Comprehensive unit, integration, and API tests
- **Production Ready**: Docker support, CI/CD pipelines, and structured logging

### Advanced Features

- **Multi-Site Analysis**: Compare performance across different facilities
- **Department-Level Insights**: Drill-down analysis by operational departments
- **Time-Series Analysis**: Daily, weekly, and monthly performance aggregation
- **Baseline Comparison**: Compare current performance against historical baselines
- **Severity Classification**: Automated severity assessment (LOW, MEDIUM, HIGH, CRITICAL)
- **Confidence Scoring**: AI confidence levels for analysis and recommendations

## 🏗️ Architecture

### High-Level Architecture

```mermaid
graph TD
    A[User / Application] --> B[FastAPI REST API]
    B --> C[Data Ingestion]
    B --> D[Analytics API]
    C --> E[Data Validation]
    E --> F[Data Cleaning]
    F --> G[PostgreSQL]
    D --> H[KPI Engine]
    D --> I[Trend Analysis]
    D --> J[Anomaly Detection]
    J --> K[Root Cause Analyzer]
    K --> L[LLM Service]
    L --> M[Explanation + Recommendations]
    H --> G
    I --> G
    J --> G
    K --> G
```

### System Components

```mermaid
graph LR
    A[API Layer] --> B[Services Layer]
    B --> C[Analytics Layer]
    B --> D[Repositories Layer]
    D --> E[Database Layer]
    C --> F[LLM Integration]
    B --> G[Validation Layer]
```

### Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant V as Validation
    participant Q as Quality
    participant DB as PostgreSQL
    participant KPI as KPI Engine
    participant AN as Anomaly Detection
    participant RC as Root Cause
    participant LLM as AI Service
    
    U->>API: Upload Dataset
    API->>V: Validate Schema
    V->>Q: Check Quality
    Q->>DB: Store Records
    API->>KPI: Calculate KPIs
    KPI->>DB: Store Results
    API->>AN: Detect Anomalies
    AN->>DB: Store Anomalies
    API->>RC: Analyze Root Cause
    RC->>LLM: Get AI Insights
    LLM->>RC: Explanations
    RC->>API: Results
    API->>U: Analysis Report
```

## 🛠️ Technology Stack

### Core Technologies

- **Python 3.12+**: Primary programming language
- **FastAPI**: High-performance REST API framework
- **PostgreSQL**: Relational database for data storage
- **SQLAlchemy**: ORM and database toolkit
- **Alembic**: Database migration tool

### Data Processing

- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Scikit-learn**: Machine learning algorithms (optional)

### AI Integration

- **OpenAI API**: LLM integration for AI-powered insights
- **Pydantic**: Data validation and settings management

### DevOps & Testing

- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Pytest**: Testing framework
- **GitHub Actions**: CI/CD automation

### Monitoring & Support

- **Redis**: Caching and background job queue (optional)
- **Celery**: Distributed task queue (optional)
- **Structured Logging**: JSON-formatted logs for analysis

## 📊 Data Processing Workflow

### Ingestion Pipeline

```mermaid
graph TD
    A[Upload File] --> B{File Type}
    B -->|CSV| C[Parse CSV]
    B -->|JSON| D[Parse JSON]
    C --> E[Schema Validation]
    D --> E
    E --> F{Valid?}
    F -->|No| G[Return Errors]
    F -->|Yes| H[Data Cleaning]
    H --> I[Quality Assessment]
    I --> J[Normalization]
    J --> K[Database Storage]
    K --> L[Analysis Trigger]
    L --> M[Return Success]
```

### Validation Steps

1. **File Validation**: Check file type and format
2. **Schema Validation**: Verify required columns and data types
3. **Data Validation**: Check value ranges, dates, and business rules
4. **Quality Assessment**: Calculate completeness, uniqueness, and validity scores
5. **Cleaning**: Remove duplicates, handle missing values, normalize formats

## 🧮 KPI Calculations

### Supported KPIs

#### Throughput
```python
Throughput = Processed Units / Labor Hours
```
- **Unit**: Units per hour
- **Description**: Output per labor hour
- **Higher is better**

#### Plan Attainment
```python
Plan Attainment = (Processed Units / Planned Units) × 100
```
- **Unit**: Percentage
- **Description**: Achievement against planned targets
- **Higher is better**

#### Error Rate
```python
Error Rate = (Errors / Processed Units) × 100
```
- **Unit**: Percentage
- **Description**: Frequency of errors in processing
- **Lower is better**

#### Productivity
```python
Productivity = Completed Work / Labor Hours
```
- **Unit**: Units per hour
- **Description**: Efficiency of labor utilization
- **Higher is better**

#### SLA Achievement
```python
SLA Achievement = (Successful Events / Total Events) × 100
```
- **Unit**: Percentage
- **Description**: Service level agreement compliance
- **Higher is better**

#### Variance
```python
Variance = Actual - Planned
```
- **Unit**: Units
- **Description**: Absolute difference from plan
- **Context dependent**

#### Variance Percent
```python
Variance % = ((Actual - Planned) / Planned) × 100
```
- **Unit**: Percentage
- **Description**: Relative difference from plan
- **Context dependent**

### Error Handling

- **Division by Zero**: Returns default value or raises exception
- **Missing Values**: Skips calculation or uses interpolation
- **Invalid Ranges**: Validates negative/inappropriate values
- **Type Errors**: Handles string-to-number conversion failures

## 🔍 Anomaly Detection Methods

### Z-Score Method

**Algorithm**: Detects values that deviate significantly from the mean

```python
Z-Score = (Value - Mean) / Standard Deviation
```

**Configuration**:
- Default threshold: 3.0 standard deviations
- Severity classification based on multiple of threshold

**Best For**: Normally distributed data, sudden spikes/drops

### IQR Method

**Algorithm**: Uses interquartile range to identify outliers

```python
IQR = Q3 - Q1
Lower Bound = Q1 - (1.5 × IQR)
Upper Bound = Q3 + (1.5 × IQR)
```

**Configuration**:
- Default multiplier: 1.5
- Robust to extreme values

**Best For**: Skewed distributions, robust outlier detection

### Rolling Average Method

**Algorithm**: Compares current values to moving average

```python
Rolling Deviation = |Current Value - Rolling Mean| / Rolling Std
```

**Configuration**:
- Default window size: 5 periods
- Threshold multiplier: 2.0

**Best For**: Time-series data, trend-aware detection

### Severity Classification

```mermaid
graph TD
    A[Anomaly Detected] --> B{Score >= 3x Threshold}
    B -->|Yes| C[CRITICAL]
    B -->|No| D{Score >= 2x Threshold}
    D -->|Yes| E[HIGH]
    D -->|No| F{Score >= 1.5x Threshold}
    F -->|Yes| G[MEDIUM]
    F -->|No| H[LOW]
```

## 🔬 Root Cause Analysis Workflow

### Analysis Process

```mermaid
graph TD
    A[Anomaly Detected] --> B[Collect Context Data]
    B --> C[Compare Baseline vs Current]
    C --> D[Calculate Metric Changes]
    D --> E[Generate Evidence]
    E --> F[Identify Patterns]
    F --> G[Generate Potential Causes]
    G --> H[Create Recommendations]
    H --> I[Calculate Confidence]
    I --> J[AI Enhancement]
    J --> K[Final Report]
```

### Evidence Generation

The system analyzes related metrics to build evidence:

- **Labor Changes**: Decreased staffing levels
- **Volume Changes**: Unexpected input/output variations
- **Error Patterns**: Quality issues or equipment problems
- **Efficiency Metrics**: Throughput and productivity changes
- **SLA Performance**: Service level compliance issues

### Confidence Scoring

- **High**: Multiple strong evidence sources with consistent patterns
- **Medium**: Some evidence with moderate significance
- **Low**: Limited evidence or conflicting signals

## 🤖 AI Integration

### AI-Assisted Analysis

The LLM integration enhances analysis by:

1. **Executive Summaries**: High-level overviews for stakeholders
2. **Natural Language Explanations**: Complex insights in accessible language
3. **Contextual Recommendations**: Tailored suggestions based on evidence
4. **Confidence Assessment**: AI confidence in its own analysis

### System Prompts

The system uses structured prompts that:

- **Enforce Data Accuracy**: AI cannot invent metrics
- **Require Evidence-Based Claims**: All statements must reference calculated data
- **Specify Response Format**: Structured JSON responses for parsing
- **Define Business Context**: Operational terminology and objectives

### Response Validation

- **Pydantic Models**: Type-safe response parsing
- **Fallback Mechanisms**: Mock responses when AI unavailable
- **Error Handling**: Graceful degradation on API failures

### Important AI Rule

> The LLM must **not invent operational metrics**. All numerical claims must come from calculated application data. The AI layer should explain analyzed evidence, not manufacture evidence.

## 🌐 API Endpoints

### Health Endpoints

```mermaid
graph LR
    A[GET /api/v1/health] --> B[Health Check]
    C[GET /api/v1/ready] --> D[Readiness Check]
```

### Dataset Management

```mermaid
graph LR
    A[POST /api/v1/datasets] --> B[Upload Dataset]
    C[GET /api/v1/datasets] --> D[List Datasets]
    E[GET /api/v1/datasets/{id}] --> F[Get Dataset]
    G[DELETE /api/v1/datasets/{id}] --> H[Delete Dataset]
```

### Analytics Endpoints

```mermaid
graph LR
    A[POST /api/v1/analytics/kpis] --> B[Calculate KPIs]
    C[POST /api/v1/analytics/trends] --> D[Analyze Trends]
    E[POST /api/v1/anomalies] --> F[Detect Anomalies]
    G[POST /api/v1/root-cause] --> H[Root Cause Analysis]
    I[POST /api/v1/summary] --> J[AI Summary]
```

### Reporting Endpoints

```mermaid
graph LR
    A[POST /api/v1/reports] --> B[Generate Report]
    C[GET /api/v1/reports/summary] --> D[Executive Summary]
```

### API Documentation

- **Swagger UI**: `/docs` - Interactive API documentation
- **ReDoc**: `/redoc` - Alternative documentation format

## 🗄️ Database Design

### Schema Overview

```mermaid
erDiagram
    DATASETS ||--o{ OPERATIONAL_RECORDS : contains
    DATASETS ||--o{ ANALYSIS_RUNS : generates
    DATASETS ||--o{ REPORTS : produces
    ANALYSIS_RUNS ||--o{ KPI_RESULTS : creates
    ANALYSIS_RUNS ||--o{ ANOMALIES : detects
    ANALYSIS_RUNS ||--o{ ROOT_CAUSE_RESULTS : analyzes
    ANOMALIES ||--o| ROOT_CAUSE_RESULTS : explains
    
    DATASETS {
        string id PK
        string name
        string source_type
        string file_name
        int row_count
        int valid_row_count
        int rejected_row_count
        string status
        json metadata
        timestamp created_at
        timestamp updated_at
    }
    
    OPERATIONAL_RECORDS {
        string id PK
        string dataset_id FK
        timestamp timestamp
        string site
        string department
        float processed_units
        float planned_units
        float labor_hours
        int errors
        float sla_target
        json metadata
        timestamp created_at
    }
    
    ANALYSIS_RUNS {
        string id PK
        string dataset_id FK
        string analysis_type
        string status
        json parameters
        json results
        string error_message
        timestamp started_at
        timestamp completed_at
    }
```

### Key Tables

- **datasets**: Metadata for uploaded datasets
- **operational_records**: Individual operational data points
- **analysis_runs**: Track analysis executions
- **kpi_results**: Calculated KPI values
- **anomalies**: Detected anomalies with context
- **root_cause_results**: AI-enhanced root cause analysis
- **reports**: Generated analysis reports

### Indexes

- Foreign key indexes for join performance
- Timestamp indexes for time-based queries
- Site and department indexes for filtering
- Metric name indexes for KPI lookups

## 📁 Sample Dataset

### Data Structure

```json
{
  "timestamp": "2026-08-25T10:00:00Z",
  "site": "SITE-01",
  "department": "Outbound",
  "processed_units": 1520,
  "planned_units": 1600,
  "labor_hours": 18.4,
  "errors": 12,
  "sla_target": 95
}
```

### Sample Data Generation

```bash
# Generate sample operational data
python scripts/generate_sample_data.py
```

This creates:
- **Normal operations**: 800 records of typical performance
- **Anomaly periods**: 200 records with intentional anomalies
- **Realistic patterns**: Daily cycles, site variations, department differences

### Data Characteristics

- **Sites**: SITE-01, SITE-02, SITE-03 (performance variations)
- **Departments**: Inbound, Outbound, Quality, Packing
- **Time Period**: August 1-25, 2026 (hourly data)
- **Anomalies**: Throughput drops, error spikes, labor shortages

## 🚀 Local Setup

### Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis (optional, for caching)

### Installation

```bash
# Clone repository
git clone https://github.com/dthumar1/AI-Operations-Analyzer.git
cd AI-Operations-Analyzer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Set up database
createdb operations_analyzer
alembic upgrade head

# Generate sample data
python scripts/generate_sample_data.py

# Run application
uvicorn app.main:app --reload
```

### Configuration

Edit `.env` file:

```env
APP_ENV=development
DATABASE_URL=postgresql://user:password@localhost:5432/operations_analyzer
LLM_API_KEY=your_openai_api_key
LLM_MODEL=gpt-4
LOG_LEVEL=INFO
```

### Verification

```bash
# Check health endpoint
curl http://localhost:8000/api/v1/health

# Access API documentation
open http://localhost:8000/docs
```

## 🐳 Docker Instructions

### Quick Start

```bash
# Build and start all services
docker compose up --build

# The application will be available at http://localhost:8000
# API documentation at http://localhost:8000/docs
```

### Docker Commands

```bash
# Start services
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f web

# Rebuild specific service
docker compose up --build web

# Run database migrations
docker compose exec web alembic upgrade head

# Generate sample data
docker compose exec web python scripts/generate_sample_data.py
```

### Service Architecture

```mermaid
graph TD
    A[Docker Compose] --> B[PostgreSQL]
    A --> C[Redis]
    A --> D[FastAPI App]
    D --> B
    D --> C
    B --> E[Data Volume]
    C --> F[Cache Volume]
```

### Production Considerations

- Use environment-specific `.env` files
- Configure proper resource limits
- Set up log aggregation
- Enable health checks
- Use secrets management for sensitive data

## 🧪 Testing

### Test Structure

```
tests/
├── unit/              # Unit tests for individual components
├── integration/       # Integration tests for service interactions
└── api/              # API endpoint tests
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/api/

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_calculations.py
```

### Test Coverage

The project includes comprehensive tests for:

- KPI calculation formulas
- Anomaly detection algorithms
- Data validation logic
- Quality assessment metrics
- API endpoint functionality
- Database operations
- Error handling

### Continuous Integration

Tests run automatically on:
- Pull requests
- Pushes to main/develop branches
- Code coverage reporting via Codecov

## 📞 Example API Calls

### Upload Dataset

```bash
curl -X POST "http://localhost:8000/api/v1/datasets?name=August Operations" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_data/operational_data.csv"
```

### Calculate KPIs

```bash
curl -X POST "http://localhost:8000/api/v1/analytics/kpis" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "dataset-123",
    "start_date": "2026-08-01T00:00:00Z",
    "end_date": "2026-08-25T23:59:59Z"
  }'
```

### Detect Anomalies

```bash
curl -X POST "http://localhost:8000/api/v1/analytics/anomalies" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "dataset-123",
    "metric_name": "throughput",
    "detection_method": "zscore"
  }'
```

### Generate Report

```bash
curl -X POST "http://localhost:8000/api/v1/reports" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "dataset-123",
    "name": "Monthly Performance Report",
    "report_type": "detailed",
    "date_range_start": "2026-08-01T00:00:00Z",
    "date_range_end": "2026-08-25T23:59:59Z"
  }'
```

## ⚠️ Error Handling

### Error Types

- **DataValidationException**: Invalid data format or values
- **DataIngestionException**: File upload or processing failures
- **KPICalculationException**: KPI calculation errors
- **AnomalyDetectionException**: Anomaly detection failures
- **LLMServiceException**: AI service integration issues
- **DatabaseException**: Database operation failures
- **ResourceNotFoundException**: Requested resource not found

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong",
  "error_type": "Specific error type",
  "context": {
    "dataset_id": "dataset-123",
    "operation": "kpi_calculation"
  }
}
```

### Handling Strategies

- **Validation Errors**: Return detailed validation feedback
- **Processing Errors**: Safe rollback and cleanup
- **External Service Failures**: Graceful degradation
- **Database Errors**: Transaction rollback and logging

## 📝 Logging

### Log Format

Structured JSON logging includes:

```json
{
  "timestamp": "2026-08-25T10:00:00Z",
  "level": "INFO",
  "logger": "app.services.kpi_service",
  "message": "Calculating KPIs for dataset dataset-123",
  "request_id": "req-abc123",
  "dataset_id": "dataset-123",
  "operation": "kpi_calculation",
  "duration_ms": 1250,
  "records_processed": 1000,
  "status": "success"
}
```

### Log Levels

- **DEBUG**: Detailed diagnostic information
- **INFO**: General operational information
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error events that don't stop execution
- **CRITICAL**: Serious errors requiring immediate attention

### Configuration

```env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## 🔒 Security

### Security Features

- **Input Validation**: All inputs validated using Pydantic models
- **SQL Injection Prevention**: Parameterized queries via SQLAlchemy
- **File Upload Security**: Filename sanitization and type validation
- **API Key Management**: Environment variable configuration
- **Secrets Protection**: No secrets in code or logs
- **CORS Configuration**: Configurable cross-origin resource sharing

### Best Practices

- Never commit `.env` files or API keys
- Use strong database passwords
- Implement rate limiting in production
- Regular security updates for dependencies
- Monitor for suspicious activity
- Implement proper authentication/authorization

### Production Security

- Enable HTTPS/TLS
- Implement authentication middleware
- Use secrets management (AWS Secrets Manager, etc.)
- Regular security audits
- Network segmentation
- Database encryption at rest

## 🏭 Production Considerations

### Scalability

- **Horizontal Scaling**: Stateless API design enables multiple instances
- **Database Scaling**: Read replicas for query performance
- **Caching**: Redis for frequently accessed data
- **Background Jobs**: Celery for long-running analyses

### Monitoring

- **Application Metrics**: Performance and operational metrics
- **Database Monitoring**: Query performance and connection pooling
- **Error Tracking**: Sentry or similar for error aggregation
- **Log Aggregation**: ELK stack or cloud logging services

### High Availability

- **Database Replication**: Multi-AZ deployment
- **Load Balancing**: Distribute traffic across instances
- **Health Checks**: Automated health monitoring
- **Graceful Degradation**: Fallback mechanisms for AI services

### Deployment Strategy

- **Blue-Green Deployment**: Zero-downtime updates
- **Canary Releases**: Gradual rollout of new features
- **Rollback Capability**: Quick revert if issues arise
- **Configuration Management**: Environment-specific configs

## 🔮 Future Improvements

### Planned Features

- **Real-Time Analysis**: Streaming data processing
- **Advanced ML Models**: Predictive analytics and forecasting
- **Interactive Dashboards**: Web-based visualization interface
- **Alert System**: Automated notifications for anomalies
- **Multi-User Support**: Authentication and authorization
- **Export Options**: PDF, Excel, and scheduled reports
- **Custom KPIs**: User-defined KPI formulas
- **Integration Hub**: Connect to external data sources

### Technical Enhancements

- **GraphQL API**: Alternative to REST for complex queries
- **WebSocket Support**: Real-time updates
- **Advanced Caching**: Multi-layer caching strategy
- **Database Optimization**: Query optimization and indexing
- **Microservices Architecture**: Service decomposition for scale

### Data Science Features

- **Predictive Maintenance**: Equipment failure prediction
- **Demand Forecasting**: Volume prediction and planning
- **Process Optimization**: ML-based workflow optimization
- **Anomaly Classification**: Categorize anomaly types
- **Causal Inference**: Advanced root cause determination

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📧 Support

For support, please open an issue in the GitHub repository or contact the development team.

---

**Built with ❤️ using Python, FastAPI, and modern data engineering practices.**
