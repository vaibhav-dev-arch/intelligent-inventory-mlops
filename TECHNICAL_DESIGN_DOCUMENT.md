# Technical Design Document (TDD)
## Intelligent Inventory Management System with MLOps

**Document Version:** 1.0  
**Date:** November 2025  
**Status:** Approved

---

## 1. Introduction

### 1.1 Purpose
This document describes the technical architecture, design decisions, and implementation details for the Intelligent Inventory Management System with MLOps. It serves as a reference for developers, architects, and operations teams.

### 1.2 Scope
This document covers:
- System architecture and component design
- Technology stack and rationale
- Data models and database schema
- ML pipeline architecture
- API design and implementation
- Security and performance considerations
- Deployment architecture

### 1.3 Document Structure
- Section 2: System Architecture Overview
- Section 3: Technology Stack
- Section 4: Component Design
- Section 5: Data Architecture
- Section 6: ML Pipeline Architecture
- Section 7: API Design
- Section 8: Security Design
- Section 9: Performance and Scalability
- Section 10: Deployment Architecture

---

## 2. System Architecture Overview

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Client Applications                          │
│              (Web Apps, Mobile Apps, External Systems)            │
└────────────────────────────┬──────────────────────────────────────┘
                             │
                             │ HTTP/REST API
                             │
┌────────────────────────────▼──────────────────────────────────────┐
│                    API Layer (FastAPI)                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Inventory  │  │   Forecast   │  │  Optimize    │          │
│  │  Router    │  │    Router    │  │   Router     │          │
│  └────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬──────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│  Business      │  │   ML Models     │  │   MLOps        │
│  Logic Layer   │  │   Layer         │  │   Layer        │
│                │  │                 │  │                │
│  - Inventory   │  │  - XGBoost      │  │  - MLflow      │
│  - Optimization│  │  - Prophet      │  │  - Model       │
│  - Validation  │  │  - Linear Reg   │  │    Registry    │
└───────┬────────┘  └────────┬────────┘  └───────┬────────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────────┐
│                    Data Layer                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Database    │  │   MLflow     │  │   File       │          │
│  │ (PostgreSQL/ │  │   Tracking   │  │   Storage   │          │
│  │   SQLite)    │  │   Server     │  │   (Models)  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────────────────────────────────────────────────┘
```

### 2.2 Architecture Patterns

**Layered Architecture:**
- **Presentation Layer**: FastAPI REST API
- **Business Logic Layer**: Core business rules and algorithms
- **Data Access Layer**: Database abstraction (SQLAlchemy ORM)
- **ML Layer**: Model training, inference, and management

**Microservices-Ready:**
- Modular component design
- Stateless API design
- Independent scaling capabilities
- Service boundaries clearly defined

**MLOps Pipeline:**
- Automated model training
- Model versioning and registry
- Continuous monitoring
- Automated retraining triggers

---

## 3. Technology Stack

### 3.1 Backend Framework

**FastAPI**
- **Rationale**: 
  - High performance (comparable to Node.js and Go)
  - Automatic API documentation (OpenAPI/Swagger)
  - Type hints and Pydantic validation
  - Async/await support
  - Modern Python framework
- **Version**: Latest stable
- **Key Features Used**:
  - Dependency injection
  - Request/response models (Pydantic)
  - Automatic validation
  - CORS middleware

### 3.2 Database

**Primary Database: PostgreSQL (Production) / SQLite (Development)**
- **Rationale**:
  - PostgreSQL: Production-grade, ACID compliance, advanced features
  - SQLite: Simple development setup, zero configuration
- **ORM**: SQLAlchemy
  - Database abstraction
  - Migration support
  - Relationship management
  - Query optimization

**Database Schema:**
- `inventory_items`: Product catalog
- `sales_records`: Historical sales data
- `forecasts`: Stored predictions
- `model_metadata`: Model versioning and tracking

### 3.3 Machine Learning Stack

**Core ML Libraries:**
- **scikit-learn**: Linear regression, utilities
- **XGBoost**: Gradient boosting for complex patterns
- **Prophet**: Time series forecasting (Facebook)
- **pandas/numpy**: Data manipulation and numerical operations

**MLOps Tools:**
- **MLflow**: Model versioning, experiment tracking, model registry
- **DVC** (optional): Data version control

### 3.4 Data Processing

**pandas**: Data manipulation and feature engineering
- Time series operations
- Data cleaning and transformation
- Feature creation

**numpy**: Numerical computations
- Array operations
- Mathematical functions

### 3.5 Development Tools

**Code Quality:**
- **pytest**: Unit and integration testing
- **black**: Code formatting
- **flake8**: Linting

**Configuration:**
- **PyYAML**: Configuration file parsing
- **python-dotenv**: Environment variable management

### 3.6 Deployment

**Application Server:**
- **uvicorn**: ASGI server for FastAPI
- **gunicorn** (optional): Production WSGI server

**Containerization:**
- **Docker**: Containerization (recommended)
- **Docker Compose**: Multi-container orchestration

**Monitoring (Optional):**
- **Prometheus**: Metrics collection
- **Grafana**: Visualization

---

## 4. Component Design

### 4.1 API Layer Components

#### 4.1.1 Main Application (`src/api/main.py`)
**Responsibilities:**
- Application initialization
- Middleware configuration (CORS)
- Router registration
- Health check endpoint

**Key Components:**
```python
app = FastAPI(
    title="Intelligent Inventory Management System",
    description="MLOps-based inventory management",
    version="1.0.0"
)
```

#### 4.1.2 Inventory Router (`src/api/inventory.py`)
**Endpoints:**
- `GET /inventory`: List items (paginated, filtered)
- `GET /inventory/{item_id}`: Get specific item
- `POST /inventory`: Create item
- `PUT /inventory/{item_id}`: Update item
- `DELETE /inventory/{item_id}`: Delete item
- `GET /inventory/low-stock`: Get low stock items

**Design Patterns:**
- Repository pattern (via SQLAlchemy ORM)
- Dependency injection for database sessions
- Pydantic models for validation

#### 4.1.3 Forecast Router (`src/api/forecast.py`)
**Endpoints:**
- `GET /forecast/{item_id}`: Generate forecast
- `POST /forecast/batch`: Batch forecasting

**Design Patterns:**
- Strategy pattern for model selection
- Factory pattern for model creation
- Lazy loading of models

#### 4.1.4 Optimization Router (`src/api/optimize.py`)
**Endpoints:**
- `POST /optimize`: Generate optimization recommendations

**Design Patterns:**
- Template method pattern for optimization algorithm
- Chain of responsibility for recommendation logic

### 4.2 Business Logic Layer

#### 4.2.1 Demand Forecaster (`src/models/demand_forecaster.py`)
**Architecture:**
- Base class for all forecasters
- Concrete implementations: XGBoost, Prophet, Linear Regression
- Feature engineering pipeline
- Model training and inference

**Class Hierarchy:**
```
BaseForecaster (Abstract)
├── XGBoostForecaster
├── ProphetForecaster
└── LinearRegressionForecaster

DemandForecaster (Facade)
```

**Key Methods:**
- `prepare_features()`: Feature engineering
- `train()`: Model training
- `forecast()`: Generate predictions

#### 4.2.2 Reorder Optimization (`src/models/reorder_optimization.py`)
**Responsibilities:**
- Calculate optimal stock levels
- Generate reordering recommendations
- Cost impact analysis

**Algorithm:**
```
optimal_stock = (avg_daily_demand × horizon_days) + safety_stock
safety_stock = avg_daily_demand × 0.2
optimal_stock = clamp(optimal_stock, min_stock, max_stock)
```

#### 4.2.3 Anomaly Detection (`src/models/anomaly_detection.py`)
**Responsibilities:**
- Detect unusual demand patterns
- Identify outliers in sales data
- Alert on anomalies

### 4.3 MLOps Layer

#### 4.3.1 Model Registry (`src/mlops/model_registry.py`)
**Responsibilities:**
- Model versioning via MLflow
- Model storage and retrieval
- Experiment tracking
- Model metadata management

**MLflow Integration:**
- Experiment: `inventory_forecasting`
- Tags: `item_id`, `model_type`
- Artifacts: Model files, metrics, parameters

**Key Methods:**
- `log_model()`: Register new model
- `get_latest_model()`: Retrieve latest model
- `get_latest_version()`: Get model version
- `list_models()`: List all models

#### 4.3.2 Training Pipeline (`src/training/train_models.py`)
**Pipeline Stages:**
1. Data extraction
2. Feature engineering
3. Data splitting (train/validation/test)
4. Model training (multiple types)
5. Model evaluation
6. Model selection
7. Model registration
8. Model deployment

**Configuration-Driven:**
- YAML configuration file
- Environment variables
- Command-line arguments

### 4.4 Data Layer

#### 4.4.1 Database Models (`src/utils/models.py`)
**SQLAlchemy Models:**
- `InventoryItem`: Product catalog
- `SalesRecord`: Historical sales
- `Forecast`: Stored predictions
- `ModelMetadata`: Model tracking

**Relationships:**
- `InventoryItem` → `SalesRecord` (one-to-many)
- `InventoryItem` → `Forecast` (one-to-many)

#### 4.4.2 Database Configuration (`src/utils/database.py`)
**Features:**
- Connection pooling
- Session management
- Database URL from environment
- SQLite/PostgreSQL support

#### 4.4.3 Schemas (`src/utils/schemas.py`)
**Pydantic Models:**
- Request/response validation
- Type checking
- Automatic documentation
- Serialization/deserialization

---

## 5. Data Architecture

### 5.1 Database Schema

#### 5.1.1 Inventory Items Table
```sql
CREATE TABLE inventory_items (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(100) NOT NULL,
    current_stock INTEGER NOT NULL DEFAULT 0,
    min_stock INTEGER NOT NULL DEFAULT 0,
    max_stock INTEGER NOT NULL DEFAULT 1000,
    unit_price FLOAT NOT NULL,
    supplier VARCHAR(255),
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sku (sku),
    INDEX idx_category (category),
    INDEX idx_name (name)
);
```

#### 5.1.2 Sales Records Table
```sql
CREATE TABLE sales_records (
    id INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    sale_date TIMESTAMP NOT NULL,
    price FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES inventory_items(id),
    INDEX idx_item_id (item_id),
    INDEX idx_sale_date (sale_date)
);
```

#### 5.1.3 Forecasts Table
```sql
CREATE TABLE forecasts (
    id INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL,
    forecast_date TIMESTAMP NOT NULL,
    predicted_demand FLOAT NOT NULL,
    confidence_lower FLOAT,
    confidence_upper FLOAT,
    model_version VARCHAR(100) NOT NULL,
    model_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES inventory_items(id),
    INDEX idx_item_id (item_id),
    INDEX idx_forecast_date (forecast_date)
);
```

#### 5.1.4 Model Metadata Table
```sql
CREATE TABLE model_metadata (
    id INTEGER PRIMARY KEY,
    model_type VARCHAR(50) NOT NULL,
    model_version VARCHAR(100) UNIQUE NOT NULL,
    mlflow_run_id VARCHAR(100),
    is_active INTEGER DEFAULT 1,
    performance_metrics TEXT,  -- JSON
    trained_at TIMESTAMP NOT NULL,
    deployed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_model_type (model_type),
    INDEX idx_is_active (is_active)
);
```

### 5.2 Data Flow

#### 5.2.1 Sales Data Flow
```
Sales Transaction → API Endpoint → Database → SalesRecord Table
                                                      │
                                                      ▼
                                            Historical Data for Training
```

#### 5.2.2 Forecast Data Flow
```
API Request → Load Sales History → Feature Engineering → Model Inference
                                                                    │
                                                                    ▼
                                                          Forecast Response
                                                                    │
                                                                    ▼
                                                          Forecast Table (Optional)
```

#### 5.2.3 Training Data Flow
```
Sales Records → Feature Engineering → Train/Val/Test Split → Model Training
                                                                        │
                                                                        ▼
                                                              Model Evaluation
                                                                        │
                                                                        ▼
                                                              MLflow Registration
                                                                        │
                                                                        ▼
                                                              Model Deployment
```

### 5.3 Data Storage

**Database:**
- Primary: PostgreSQL (production)
- Development: SQLite
- Connection pooling enabled

**Model Storage:**
- MLflow artifact store
- Local file system: `models/deployed/`
- Model versioning via MLflow

**Data Versioning:**
- DVC (optional) for data version control
- MLflow for model versioning

---

## 6. ML Pipeline Architecture

### 6.1 Training Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                    Training Pipeline                          │
└─────────────────────────────────────────────────────────────┘

Step 1: Data Extraction
├─ Query sales_records for item
├─ Filter by date range (last 90+ days)
└─ Validate minimum data requirement (30 records)

Step 2: Feature Engineering
├─ Time features (day_of_week, month, quarter)
├─ Lag features (1, 7, 30 days)
├─ Rolling statistics (7-day, 30-day averages)
└─ Seasonal indicators

Step 3: Data Splitting
├─ Train: 80%
├─ Validation: 10%
└─ Test: 10%

Step 4: Model Training
├─ Train XGBoost model
├─ Train Prophet model
└─ Train Linear Regression model

Step 5: Model Evaluation
├─ Calculate MAE, MSE, RMSE, MAPE
├─ Compare models
└─ Select best model (lowest MAPE)

Step 6: Model Registration
├─ Log to MLflow
├─ Store model artifacts
├─ Record metrics and parameters
└─ Tag with item_id and model_type

Step 7: Model Deployment
├─ Mark as active model
├─ Save checkpoint locally
└─ Update model registry
```

### 6.2 Inference Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                    Inference Pipeline                         │
└─────────────────────────────────────────────────────────────┘

Request: GET /forecast/{item_id}?horizon_days=30

Step 1: Load Item Data
└─ Query inventory_items table

Step 2: Load Sales History
└─ Query sales_records (last 90+ days)

Step 3: Load or Train Model
├─ Check MLflow for existing model
├─ If found: Load model
└─ If not found: Train on-the-fly

Step 4: Feature Engineering
└─ Apply same feature engineering as training

Step 5: Generate Forecast
├─ For Prophet: Direct future date generation
└─ For XGBoost/Linear: Create future feature vectors

Step 6: Return Results
└─ Format predictions with confidence intervals
```

### 6.3 Model Selection Strategy

**Selection Criteria:**
1. Train all three model types
2. Evaluate on validation set
3. Calculate MAPE for each
4. Select model with lowest MAPE
5. If MAPE difference < 2%, prefer XGBoost for complex patterns

**Fallback Strategy:**
- If insufficient data (< 30 records): Return error
- If model loading fails: Train on-the-fly
- If training fails: Return error with details

### 6.4 Feature Engineering

**Time Features:**
- `day_of_week`: 0-6 (Monday-Sunday)
- `day_of_month`: 1-31
- `month`: 1-12
- `quarter`: 1-4
- `year`: Year value

**Lag Features:**
- `lag_1`: Previous day demand
- `lag_7`: 7 days ago demand
- `lag_30`: 30 days ago demand

**Rolling Statistics:**
- `rolling_mean_7`: 7-day moving average
- `rolling_mean_30`: 30-day moving average
- `rolling_std_7`: 7-day standard deviation
- `rolling_std_30`: 30-day standard deviation

**Seasonal Indicators:**
- Derived from time features
- Used by Prophet for seasonality detection

---

## 7. API Design

### 7.1 API Architecture

**RESTful Design Principles:**
- Resource-based URLs
- HTTP methods for operations (GET, POST, PUT, DELETE)
- Stateless requests
- JSON request/response format

**API Versioning:**
- URL-based: `/api/v1/`
- Future versions: `/api/v2/`

### 7.2 Request/Response Patterns

#### 7.2.1 Standard Response Format
```json
{
  "data": { ... },
  "metadata": {
    "timestamp": "2025-11-08T10:00:00Z",
    "version": "1.0.0"
  }
}
```

#### 7.2.2 Error Response Format
```json
{
  "detail": "Error message description",
  "error_code": "ERROR_CODE",
  "timestamp": "2025-11-08T10:00:00Z"
}
```

### 7.3 API Endpoints Summary

**Inventory Management:**
- `GET /api/v1/inventory` - List items
- `GET /api/v1/inventory/{id}` - Get item
- `POST /api/v1/inventory` - Create item
- `PUT /api/v1/inventory/{id}` - Update item
- `DELETE /api/v1/inventory/{id}` - Delete item
- `GET /api/v1/inventory/low-stock` - Low stock items

**Forecasting:**
- `GET /api/v1/forecast/{id}` - Get forecast
- `POST /api/v1/forecast/batch` - Batch forecast

**Optimization:**
- `POST /api/v1/optimize` - Get recommendations

**System:**
- `GET /health` - Health check
- `GET /` - API info
- `GET /docs` - Swagger UI

### 7.4 API Documentation

**Automatic Documentation:**
- OpenAPI/Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

**Documentation Features:**
- Request/response schemas
- Example requests
- Authentication requirements
- Error responses

---

## 8. Security Design

### 8.1 Authentication & Authorization

**Current State (v1.0):**
- No authentication implemented
- Assumed handled by API gateway or reverse proxy

**Future Implementation:**
- JWT token-based authentication
- Role-based access control (RBAC)
- API key authentication option

### 8.2 Input Validation

**Pydantic Models:**
- Automatic request validation
- Type checking
- Constraint validation
- Custom validators

**Validation Rules:**
- SKU uniqueness
- Stock level constraints (min < max)
- Price validation (> 0)
- Date format validation

### 8.3 SQL Injection Prevention

**SQLAlchemy ORM:**
- Parameterized queries
- No raw SQL with user input
- Query builder pattern

### 8.4 Data Protection

**Sensitive Data:**
- No PII stored (inventory data only)
- Database credentials in environment variables
- Connection strings encrypted in transit

**Future Enhancements:**
- Data encryption at rest
- TLS/SSL for API communication
- Audit logging

### 8.5 Rate Limiting

**Current State:**
- Not implemented in v1.0

**Future Implementation:**
- Rate limiting middleware
- Per-IP or per-API-key limits
- Configurable thresholds

---

## 9. Performance and Scalability

### 9.1 Performance Targets

**API Response Times:**
- Inventory CRUD: < 200ms
- Forecast generation: < 2 seconds
- Optimization (single item): < 3 seconds
- Optimization (100 items): < 5 minutes

**Database Queries:**
- Simple queries: < 100ms
- Complex queries: < 500ms
- Batch operations: < 2 seconds

**Model Inference:**
- Single forecast: < 1 second
- Batch forecast (10 items): < 10 seconds

### 9.2 Optimization Strategies

#### 9.2.1 Database Optimization
- **Indexing**: Key fields indexed (sku, item_id, sale_date)
- **Query Optimization**: Efficient joins, proper WHERE clauses
- **Connection Pooling**: SQLAlchemy connection pooling
- **Caching**: Future: Redis for frequently accessed data

#### 9.2.2 Model Optimization
- **Model Caching**: Loaded models cached in memory
- **Lazy Loading**: Models loaded on-demand
- **Batch Processing**: Batch forecasts for efficiency

#### 9.2.3 API Optimization
- **Async Operations**: FastAPI async/await support
- **Pagination**: Large result sets paginated
- **Response Compression**: Future: gzip compression

### 9.3 Scalability Design

**Horizontal Scaling:**
- Stateless API design
- Shared database
- Load balancer support
- Container-based deployment

**Vertical Scaling:**
- Database connection pooling
- Model caching
- Efficient algorithms

**Scalability Limits:**
- Database: Primary bottleneck
- Model inference: CPU-bound
- API: Stateless, easily scalable

### 9.4 Caching Strategy

**Current State:**
- No caching implemented

**Future Implementation:**
- **Redis**: Cache frequently accessed data
- **Model Caching**: Cache loaded models
- **Forecast Caching**: Cache recent forecasts (TTL: 1 hour)
- **Cache Invalidation**: On data updates

---

## 10. Deployment Architecture

### 10.1 Development Environment

**Components:**
- FastAPI application (uvicorn)
- SQLite database
- MLflow (local or remote)
- Local file storage

**Setup:**
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python scripts/init_db.py

# Train models
python src/training/train_models.py

# Start API
uvicorn src.api.main:app --reload
```

### 10.2 Production Environment

**Recommended Architecture:**
```
┌─────────────────────────────────────────────────────────┐
│                    Load Balancer                          │
└────────────────────────┬──────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
│  API Server  │  │  API Server │  │  API Server │
│   (Pod 1)    │  │   (Pod 2)    │  │   (Pod 3)   │
└───────┬──────┘  └──────┬──────┘  └──────┬──────┘
        │                │                │
        └────────────────┼────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
│  PostgreSQL  │  │   MLflow    │  │   Redis     │
│  (Primary)   │  │   Server    │  │   (Cache)   │
└──────────────┘  └─────────────┘  └─────────────┘
```

### 10.3 Containerization

**Docker Configuration:**
```dockerfile
# Dockerfile structure
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Docker Compose:**
- API service
- PostgreSQL service
- MLflow service
- Redis service (optional)

### 10.4 Deployment Options

**Option 1: Docker Containers**
- Docker Compose for local/production
- Kubernetes for orchestration
- Container registry for images

**Option 2: Cloud Platforms**
- AWS: ECS, EKS, or EC2
- Azure: Container Instances or AKS
- GCP: Cloud Run or GKE

**Option 3: Serverless**
- AWS Lambda (with API Gateway)
- Azure Functions
- GCP Cloud Functions

### 10.5 Environment Configuration

**Environment Variables:**
```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# MLflow
MLFLOW_TRACKING_URI=http://mlflow-server:5000
MLFLOW_EXPERIMENT_NAME=inventory_forecasting

# Application
FORECAST_HORIZON_DAYS=30
MIN_STOCK_THRESHOLD=10
LOG_LEVEL=INFO
```

### 10.6 Monitoring and Logging

**Application Logging:**
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Log rotation and retention

**Metrics:**
- API request/response times
- Database query performance
- Model inference times
- Error rates

**Health Checks:**
- `/health` endpoint
- Database connectivity check
- MLflow connectivity check

**Future:**
- Prometheus metrics
- Grafana dashboards
- Alerting (PagerDuty, Slack)

---

## 11. Design Decisions and Rationale

### 11.1 Technology Choices

**FastAPI over Flask/Django:**
- Better performance
- Automatic API documentation
- Modern async support
- Type safety with Pydantic

**PostgreSQL over NoSQL:**
- ACID compliance for inventory data
- Complex queries and joins
- Mature ecosystem
- SQLAlchemy support

**MLflow over Custom Solution:**
- Industry standard
- Experiment tracking
- Model versioning
- Easy integration

**XGBoost + Prophet + Linear Regression:**
- XGBoost: Complex patterns
- Prophet: Time series seasonality
- Linear Regression: Baseline and simple patterns
- Ensemble approach for robustness

### 11.2 Architecture Decisions

**Layered Architecture:**
- Separation of concerns
- Testability
- Maintainability
- Clear boundaries

**Stateless API:**
- Horizontal scalability
- Load balancer friendly
- No session management overhead

**Configuration-Driven:**
- Easy environment-specific configs
- No code changes for config updates
- YAML for readability

### 11.3 Trade-offs

**SQLite for Development:**
- ✅ Simple setup
- ✅ No external dependencies
- ❌ Not production-ready
- ❌ Limited concurrency

**On-the-Fly Model Training:**
- ✅ No pre-training required
- ✅ Always up-to-date models
- ❌ Slower first request
- ❌ Resource intensive

**No Caching (v1.0):**
- ✅ Simpler implementation
- ✅ Always fresh data
- ❌ Slower repeated requests
- ❌ Higher database load

---

## 12. Future Enhancements

### 12.1 Short-Term (v1.1)
- Authentication and authorization
- Rate limiting
- Response caching (Redis)
- Enhanced error handling
- API versioning improvements

### 12.2 Medium-Term (v2.0)
- Web dashboard UI
- Real-time inventory updates
- Multi-warehouse support
- Supplier integration
- Automated purchase orders

### 12.3 Long-Term (v3.0)
- Advanced ML models (LSTM, Transformer)
- Real-time streaming data
- Edge deployment
- Mobile application
- Advanced analytics and reporting

---

## 13. References

### 13.1 External Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [MLflow Documentation](https://mlflow.org/docs/latest/index.html)
- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [Prophet Documentation](https://facebook.github.io/prophet/)

### 13.2 Internal Documentation
- Business Requirements Specification (BRS)
- Functional Requirements Specification (FRS)
- System Explanation Document
- API Documentation (Swagger UI)

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | November 2025 | System Documentation | Initial version |

---

## Appendix A: Database ER Diagram

```
┌──────────────────┐         ┌──────────────────┐
│ InventoryItem    │         │ SalesRecord      │
├──────────────────┤         ├──────────────────┤
│ id (PK)          │◄────────│ id (PK)          │
│ name             │   1:N   │ item_id (FK)    │
│ sku (UNIQUE)     │         │ quantity         │
│ category         │         │ sale_date        │
│ current_stock    │         │ price            │
│ min_stock        │         │ created_at       │
│ max_stock        │         └──────────────────┘
│ unit_price       │
│ supplier         │         ┌──────────────────┐
│ location         │         │ Forecast         │
│ created_at       │         ├──────────────────┤
│ updated_at       │         │ id (PK)          │
└──────────────────┘         │ item_id (FK)     │◄──┐
                             │ forecast_date    │   │
                             │ predicted_demand │   │
                             │ confidence_lower │   │
                             │ confidence_upper │   │
                             │ model_version    │   │
                             │ model_type       │   │
                             │ created_at       │   │
                             └──────────────────┘   │
                                      ▲             │
                                      │             │
                             ┌────────┴─────────┐   │
                             │ ModelMetadata   │   │
                             ├─────────────────┤   │
                             │ id (PK)         │   │
                             │ model_type      │   │
                             │ model_version   │   │
                             │ mlflow_run_id   │   │
                             │ is_active       │   │
                             │ performance_    │   │
                             │   metrics       │   │
                             │ trained_at      │   │
                             │ deployed_at     │   │
                             │ created_at      │   │
                             └─────────────────┘   │
                                                    │
                                    (No direct FK,  │
                                     linked via     │
                                     item_id)       │
```

---

## Appendix B: Component Interaction Diagram

```
┌──────────┐
│  Client  │
└────┬─────┘
     │ HTTP Request
     ▼
┌─────────────────┐
│  FastAPI App   │
│  (main.py)     │
└────┬────────────┘
     │
     ├──► Inventory Router ──► InventoryItem Model ──► Database
     │
     ├──► Forecast Router ──► DemandForecaster ──► Model Registry ──► MLflow
     │                          │
     │                          └──► XGBoost/Prophet/Linear Model
     │
     └──► Optimize Router ──► ReorderOptimization ──► DemandForecaster
```

---

This Technical Design Document provides a comprehensive overview of the system architecture, design decisions, and implementation details. It serves as a reference for development, maintenance, and future enhancements.

