"""Model monitoring script."""
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.database import SessionLocal
from src.utils.models import InventoryItem, SalesRecord, Forecast
from src.mlops.model_registry import ModelRegistry
from sklearn.metrics import mean_absolute_error, mean_squared_error

def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Absolute Percentage Error."""
    return np.mean(np.abs((y_true - y_pred) / (y_true + 1e-8))) * 100

def check_model_drift(item_id: int, model_type: str, threshold: float = 0.1) -> Dict:
    """Check for model drift."""
    db = SessionLocal()
    
    try:
        # Get recent sales data
        recent_date = datetime.now() - timedelta(days=30)
        recent_sales = db.query(SalesRecord).filter(
            SalesRecord.item_id == item_id,
            SalesRecord.sale_date >= recent_date
        ).order_by(SalesRecord.sale_date).all()
        
        if len(recent_sales) < 30:
            return {
                'item_id': item_id,
                'model_type': model_type,
                'drift_detected': False,
                'reason': 'insufficient_data'
            }
        
        # Get historical sales data for comparison
        historical_date = datetime.now() - timedelta(days=60)
        historical_sales = db.query(SalesRecord).filter(
            SalesRecord.item_id == item_id,
            SalesRecord.sale_date >= historical_date,
            SalesRecord.sale_date < recent_date
        ).order_by(SalesRecord.sale_date).all()
        
        if len(historical_sales) < 30:
            return {
                'item_id': item_id,
                'model_type': model_type,
                'drift_detected': False,
                'reason': 'insufficient_historical_data'
            }
        
        # Calculate statistics
        recent_mean = np.mean([s.quantity for s in recent_sales])
        historical_mean = np.mean([s.quantity for s in historical_sales])
        
        # Calculate drift
        drift_ratio = abs(recent_mean - historical_mean) / (historical_mean + 1e-8)
        drift_detected = drift_ratio > threshold
        
        return {
            'item_id': item_id,
            'model_type': model_type,
            'drift_detected': drift_detected,
            'drift_ratio': float(drift_ratio),
            'recent_mean': float(recent_mean),
            'historical_mean': float(historical_mean),
            'threshold': threshold
        }
    
    finally:
        db.close()

def check_model_performance(item_id: int, model_type: str, window_days: int = 30) -> Dict:
    """Check model performance on recent data."""
    db = SessionLocal()
    
    try:
        # Get recent forecasts
        recent_date = datetime.now() - timedelta(days=window_days)
        forecasts = db.query(Forecast).filter(
            Forecast.item_id == item_id,
            Forecast.model_type == model_type,
            Forecast.forecast_date >= recent_date
        ).order_by(Forecast.forecast_date).all()
        
        if len(forecasts) < 10:
            return {
                'item_id': item_id,
                'model_type': model_type,
                'status': 'insufficient_data',
                'message': 'Not enough forecasts for evaluation'
            }
        
        # Get actual sales for comparison
        actual_sales = {}
        for forecast in forecasts:
            sales = db.query(SalesRecord).filter(
                SalesRecord.item_id == item_id,
                SalesRecord.sale_date.date() == forecast.forecast_date.date()
            ).first()
            if sales:
                actual_sales[forecast.forecast_date] = sales.quantity
        
        if len(actual_sales) < 10:
            return {
                'item_id': item_id,
                'model_type': model_type,
                'status': 'insufficient_data',
                'message': 'Not enough actual sales for comparison'
            }
        
        # Calculate metrics
        y_true = []
        y_pred = []
        
        for forecast in forecasts:
            if forecast.forecast_date in actual_sales:
                y_true.append(actual_sales[forecast.forecast_date])
                y_pred.append(forecast.predicted_demand)
        
        if len(y_true) < 10:
            return {
                'item_id': item_id,
                'model_type': model_type,
                'status': 'insufficient_data',
                'message': 'Not enough matching data points'
            }
        
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)
        
        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mape = calculate_mape(y_true, y_pred)
        
        # Check if performance is acceptable
        alert_threshold = 0.2  # 20% MAPE
        performance_acceptable = mape < alert_threshold * 100
        
        return {
            'item_id': item_id,
            'model_type': model_type,
            'status': 'evaluated',
            'metrics': {
                'mae': float(mae),
                'mse': float(mse),
                'rmse': float(rmse),
                'mape': float(mape)
            },
            'performance_acceptable': performance_acceptable,
            'data_points': len(y_true)
        }
    
    finally:
        db.close()

def monitor_all_models():
    """Monitor all models in the system."""
    db = SessionLocal()
    
    try:
        # Get all items
        items = db.query(InventoryItem).all()
        
        # Get model registry
        model_registry = ModelRegistry()
        
        print("=== Model Monitoring Report ===")
        print(f"Generated at: {datetime.now()}\n")
        
        drift_results = []
        performance_results = []
        
        for item in items:
            # Check for each model type
            for model_type in ['xgboost', 'prophet', 'linear_regression']:
                # Check drift
                drift_result = check_model_drift(item.id, model_type)
                drift_results.append(drift_result)
                
                # Check performance
                perf_result = check_model_performance(item.id, model_type)
                performance_results.append(perf_result)
        
        # Print drift summary
        print("=== Drift Detection ===")
        drifted = [r for r in drift_results if r.get('drift_detected', False)]
        print(f"Models with drift detected: {len(drifted)}")
        for result in drifted:
            print(f"  Item {result['item_id']} ({result['model_type']}): "
                  f"Drift ratio: {result['drift_ratio']:.2%}")
        
        # Print performance summary
        print("\n=== Performance Monitoring ===")
        poor_performance = [
            r for r in performance_results
            if r.get('status') == 'evaluated' and not r.get('performance_acceptable', True)
        ]
        print(f"Models with poor performance: {len(poor_performance)}")
        for result in poor_performance:
            mape = result['metrics']['mape']
            print(f"  Item {result['item_id']} ({result['model_type']}): "
                  f"MAPE: {mape:.2f}%")
        
        print("\n=== Recommendations ===")
        if drifted or poor_performance:
            print("Consider retraining models for:")
            affected_items = set()
            for result in drifted + poor_performance:
                affected_items.add(result['item_id'])
            for item_id in affected_items:
                item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
                if item:
                    print(f"  - Item {item_id}: {item.name}")
        else:
            print("All models are performing well!")
    
    finally:
        db.close()

if __name__ == "__main__":
    monitor_all_models()

