# Quick Start Guide

This guide will help you get started with the Intelligent Inventory Management System with MLOps.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- PostgreSQL (optional, SQLite can be used for development)

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd intelligent-inventory-mlops
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

For development, you can use SQLite by setting:
```
DATABASE_URL=sqlite:///./inventory.db
```

## Initial Setup

1. **Initialize the database:**
```bash
python scripts/init_db.py
```

This will create the database tables and populate them with sample data (20 inventory items with 180 days of sales history).

2. **Start MLflow tracking server (optional but recommended):**
```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns
```

This will start MLflow UI at http://localhost:5000

## Training Models

Train models for all inventory items:
```bash
python src/training/train_models.py --config config/training_config.yaml
```

Train a specific model type for a specific item:
```bash
python src/training/train_models.py --item-id 1 --model-type xgboost
```

## Running the API

Start the FastAPI server:
```bash
uvicorn src.api.main:app --reload
```

Or use the Makefile:
```bash
make run
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Using the API

### Get all inventory items:
```bash
curl http://localhost:8000/api/v1/inventory
```

### Get a specific item:
```bash
curl http://localhost:8000/api/v1/inventory/1
```

### Create a new inventory item:
```bash
curl -X POST http://localhost:8000/api/v1/inventory \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Product",
    "sku": "NEW-001",
    "category": "Electronics",
    "current_stock": 100,
    "min_stock": 10,
    "max_stock": 1000,
    "unit_price": 99.99
  }'
```

### Get demand forecast:
```bash
curl http://localhost:8000/api/v1/forecast/1?horizon_days=30&model_type=xgboost
```

### Get optimization recommendations:
```bash
curl -X POST http://localhost:8000/api/v1/optimize \
  -H "Content-Type: application/json" \
  -d '{"item_ids": [1, 2, 3]}'
```

## Monitoring

Run model monitoring:
```bash
python monitoring/monitor_models.py
```

This will check for:
- Model drift
- Model performance degradation
- Recommendations for retraining

## Testing

Run tests:
```bash
pytest tests/ -v
```

Or use the Makefile:
```bash
make test
```

## Project Structure

```
intelligent-inventory-mlops/
├── src/
│   ├── api/              # FastAPI endpoints
│   ├── models/           # ML model definitions
│   ├── training/         # Training scripts
│   ├── mlops/            # MLOps components
│   └── utils/            # Utilities (database, schemas)
├── data/
│   ├── raw/              # Raw data
│   └── processed/        # Processed data
├── models/
│   ├── checkpoints/      # Model checkpoints
│   └── deployed/         # Deployed models
├── config/               # Configuration files
├── tests/                # Tests
├── monitoring/           # Monitoring scripts
└── scripts/              # Utility scripts
```

## Next Steps

1. **Customize models**: Edit `config/training_config.yaml` to adjust model parameters
2. **Add your data**: Replace sample data with your actual inventory and sales data
3. **Set up production**: Configure PostgreSQL and production MLflow tracking server
4. **Set up CI/CD**: Configure automated training and deployment pipelines
5. **Add monitoring**: Set up Prometheus and Grafana for production monitoring

## Troubleshooting

### Database connection issues
- Ensure your database is running
- Check DATABASE_URL in .env file
- For SQLite, ensure the directory exists and is writable

### MLflow connection issues
- Ensure MLflow server is running (if using remote tracking)
- Check MLFLOW_TRACKING_URI in .env file
- For local development, MLflow will use local file system

### Model training errors
- Ensure you have sufficient data (at least 30 sales records per item)
- Check that all dependencies are installed correctly
- Review training logs for specific error messages

## Support

For issues or questions, please refer to the main README.md file or check the API documentation at `/docs` endpoint.

