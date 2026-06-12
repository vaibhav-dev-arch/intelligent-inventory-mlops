"""Model training script."""
import os
import argparse
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy.orm import Session

from src.utils.database import SessionLocal
from src.utils.models import InventoryItem, SalesRecord
from src.models.demand_forecaster import DemandForecaster
from src.mlops.model_registry import ModelRegistry
from sklearn.metrics import mean_absolute_error, mean_squared_error

def load_config(config_path: str) -> Dict:
    """Load training configuration."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config

def prepare_training_data(item_id: int, db: Session) -> pd.DataFrame:
    """Prepare training data for an item."""
    sales_records = db.query(SalesRecord).filter(
        SalesRecord.item_id == item_id
    ).order_by(SalesRecord.sale_date).all()
    
    if len(sales_records) < 30:
        return None
    
    sales_data = pd.DataFrame([
        {
            'date': record.sale_date,
            'quantity': record.quantity,
            'price': record.price
        }
        for record in sales_records
    ])
    sales_data.set_index('date', inplace=True)
    sales_data = sales_data.sort_index()
    
    return sales_data

def evaluate_model(y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
    """Evaluate model performance."""
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    mape = np.mean(np.abs((y_true - y_pred) / (y_true + 1e-8))) * 100
    
    return {
        'mae': float(mae),
        'mse': float(mse),
        'rmse': float(rmse),
        'mape': float(mape)
    }

def train_model_for_item(
    item_id: int,
    model_type: str,
    config: Dict,
    db: Session
) -> Dict:
    """Train a model for a specific item."""
    # Prepare data
    sales_data = prepare_training_data(item_id, db)
    if sales_data is None:
        return {
            'item_id': item_id,
            'model_type': model_type,
            'status': 'skipped',
            'reason': 'insufficient_data'
        }
    
    # Split data
    train_split = config['training']['data']['train_split']
    split_idx = int(len(sales_data) * train_split)
    train_data = sales_data[:split_idx]
    test_data = sales_data[split_idx:]
    
    # Initialize forecaster
    model_params = config['training'].get(model_type, {})
    forecaster = DemandForecaster(model_type=model_type, **model_params)
    
    # Train model
    forecaster.train(train_data)
    
    # Evaluate on test set
    X_test, y_test = forecaster.prepare_features(test_data)
    y_pred = forecaster.forecaster.predict(X_test)
    
    metrics = evaluate_model(y_test.values, y_pred)
    
    # Log to MLflow
    model_registry = ModelRegistry()
    run_id = model_registry.log_model(
        model=forecaster.forecaster.model,
        model_type=model_type,
        item_id=item_id,
        metrics=metrics,
        params=model_params
    )
    
    # Save model locally
    model_path = f"models/checkpoints/item_{item_id}_{model_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    forecaster.forecaster.save(model_path)
    
    return {
        'item_id': item_id,
        'model_type': model_type,
        'status': 'success',
        'run_id': run_id,
        'metrics': metrics,
        'model_path': model_path
    }

def main():
    """Main training function."""
    parser = argparse.ArgumentParser(description="Train inventory forecasting models")
    parser.add_argument(
        '--config',
        type=str,
        default='config/training_config.yaml',
        help='Path to training configuration file'
    )
    parser.add_argument(
        '--item-id',
        type=int,
        default=None,
        help='Train model for specific item ID (default: all items)'
    )
    parser.add_argument(
        '--model-type',
        type=str,
        default=None,
        help='Train specific model type (default: all types)'
    )
    
    args = parser.parse_args()
    
    # Load config
    config = load_config(args.config)
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Get items to train
        if args.item_id:
            items = db.query(InventoryItem).filter(InventoryItem.id == args.item_id).all()
        else:
            items = db.query(InventoryItem).all()
        
        # Get model types to train
        model_types = config['training']['model_types']
        if args.model_type:
            model_types = [args.model_type]
        
        # Train models
        results = []
        for item in items:
            for model_type in model_types:
                print(f"Training {model_type} model for item {item.id} ({item.name})...")
                result = train_model_for_item(item.id, model_type, config, db)
                results.append(result)
                print(f"  Status: {result['status']}")
                if result['status'] == 'success':
                    print(f"  Metrics: {result['metrics']}")
        
        # Print summary
        print("\n=== Training Summary ===")
        successful = [r for r in results if r['status'] == 'success']
        skipped = [r for r in results if r['status'] == 'skipped']
        print(f"Successful: {len(successful)}")
        print(f"Skipped: {len(skipped)}")
        
    finally:
        db.close()

if __name__ == "__main__":
    main()

