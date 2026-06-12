# Intelligent Inventory Management System with MLOps

An end-to-end MLOps-based intelligent inventory management system that uses machine learning for demand forecasting, inventory optimization, and automated reordering.

## Features

- **Demand Forecasting**: ML models predict future demand for products
- **Inventory Optimization**: AI-driven recommendations for optimal stock levels
- **Automated Reordering**: Smart alerts and suggestions for restocking
- **MLOps Pipeline**: Complete ML lifecycle management with training, versioning, and deployment
- **Model Monitoring**: Real-time monitoring of model performance and drift detection
- **RESTful API**: FastAPI-based API for inventory management operations

## Project Structure

```
intelligent-inventory-mlops/
├── src/
│   ├── api/              # FastAPI application
│   ├── models/           # ML model definitions
│   ├── training/         # Training scripts
│   ├── mlops/            # MLOps pipeline components
│   └── utils/            # Utility functions
├── data/
│   ├── raw/              # Raw data
│   └── processed/        # Processed data
├── models/
│   ├── checkpoints/      # Model checkpoints
│   └── deployed/         # Deployed models
├── notebooks/            # Jupyter notebooks for exploration
├── config/               # Configuration files
├── tests/                # Unit and integration tests
├── monitoring/           # Monitoring scripts and dashboards
└── scripts/              # Utility scripts
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Initialize database:
```bash
python scripts/init_db.py
```

4. Train initial models:
```bash
python src/training/train_models.py
```

5. Start the API server:
```bash
uvicorn src.api.main:app --reload
```

## Usage

### API Endpoints

- `GET /api/v1/inventory` - Get all inventory items
- `POST /api/v1/inventory` - Add new inventory item
- `GET /api/v1/inventory/{item_id}` - Get specific item
- `PUT /api/v1/inventory/{item_id}` - Update item
- `DELETE /api/v1/inventory/{item_id}` - Delete item
- `GET /api/v1/forecast/{item_id}` - Get demand forecast
- `POST /api/v1/optimize` - Get optimization recommendations
- `GET /api/v1/health` - Health check

### Training Models

```bash
python src/training/train_models.py --config config/training_config.yaml
```

### Model Monitoring

```bash
python monitoring/monitor_models.py
```

## MLOps Pipeline

The system includes:
- **Data Versioning**: DVC for data version control
- **Model Versioning**: MLflow for experiment tracking and model registry
- **CI/CD**: Automated training and deployment pipelines
- **Monitoring**: Real-time model performance and drift detection
- **A/B Testing**: Support for model comparison and gradual rollout

## Technologies

- **Backend**: FastAPI, SQLAlchemy
- **ML**: scikit-learn, XGBoost, Prophet
- **MLOps**: MLflow, DVC
- **Database**: PostgreSQL (or SQLite for development)
- **Monitoring**: Prometheus, Grafana (optional)
