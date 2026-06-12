"""Main training pipeline with MLflow integration."""

import mlflow
import mlflow.sklearn
import mlflow.prophet
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any
import yaml
import os
from datetime import datetime

from src.utils import load_config, get_project_root, ensure_dir
from src.data.loader import load_inventory_data, preprocess_inventory_data, generate_sample_inventory_data
from src.models.demand_forecast import DemandForecastModel
from src.models.anomaly_detection import AnomalyDetectionModel
from src.models.reorder_optimization import ReorderOptimizationModel
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def train_demand_forecast_model(
    df: pd.DataFrame,
    config: Dict[str, Any],
    item_id: str = None
) -> DemandForecastModel:
    """Train demand forecasting model."""
    model_config = config['models']['demand_forecast']
    model = DemandForecastModel(model_config)
    
    # Prepare data for Prophet
    if model_config['model_type'] == 'prophet':
        # Group by item if item_id is specified
        if item_id:
            item_df = df[df['item_id'] == item_id].copy()
        else:
            # Aggregate across all items
            item_df = df.groupby('date')['sales'].sum().reset_index()
        
        # Prepare Prophet format
        prophet_df = pd.DataFrame({
            'ds': item_df['date'],
            'y': item_df['sales']
        })
        
        # Train model
        with mlflow.start_run(nested=True):
            model.train(prophet_df, item_id)
            
            # Make predictions for evaluation
            forecast = model.predict(periods=30)
            
            # Log metrics (simplified - would need actual test data)
            mlflow.log_param("model_type", model_config['model_type'])
            mlflow.log_param("forecast_horizon", model_config['forecast_horizon'])
            
            # Save model
            model_path = f"models/demand_forecast_{item_id or 'all'}.pkl"
            ensure_dir(Path(model_path).parent)
            model.save(model_path)
            mlflow.log_artifact(model_path)
    
    return model


def train_anomaly_detection_model(
    df: pd.DataFrame,
    config: Dict[str, Any]
) -> AnomalyDetectionModel:
    """Train anomaly detection model."""
    model_config = config['models']['anomaly_detection']
    model = AnomalyDetectionModel(model_config)
    
    with mlflow.start_run(nested=True):
        # Train model
        model.train(df)
        
        # Make predictions
        predictions = model.predict(df)
        anomaly_scores = model.predict_proba(df)
        
        # Calculate metrics
        n_anomalies = (predictions == -1).sum()
        anomaly_rate = n_anomalies / len(predictions)
        
        # Log metrics
        mlflow.log_param("model_type", model_config['model_type'])
        mlflow.log_param("contamination", model_config['contamination'])
        mlflow.log_metric("anomaly_rate", anomaly_rate)
        mlflow.log_metric("n_anomalies", int(n_anomalies))
        
        # Save model
        model_path = "models/anomaly_detection.pkl"
        ensure_dir(Path(model_path).parent)
        model.save(model_path)
        mlflow.log_artifact(model_path)
    
    return model


def train_reorder_optimization_model(
    df: pd.DataFrame,
    config: Dict[str, Any]
) -> ReorderOptimizationModel:
    """Train reorder optimization model."""
    model_config = config['models']['reorder_optimization']
    model = ReorderOptimizationModel(model_config)
    
    with mlflow.start_run(nested=True):
        # Calculate reorder points for all items
        reorder_df = model.calculate_for_dataframe(df)
        
        # Log metrics
        mlflow.log_param("service_level", model_config['service_level'])
        mlflow.log_param("lead_time_days", model_config['lead_time_days'])
        mlflow.log_metric("avg_reorder_point", reorder_df['reorder_point'].mean())
        mlflow.log_metric("items_need_reorder", (reorder_df['should_reorder'] == True).sum())
        
        # Save model
        model_path = "models/reorder_optimization.pkl"
        ensure_dir(Path(model_path).parent)
        model.save(model_path)
        mlflow.log_artifact(model_path)
        
        # Save reorder recommendations
        reorder_path = "data/processed/reorder_recommendations.csv"
        ensure_dir(Path(reorder_path).parent)
        reorder_df.to_csv(reorder_path, index=False)
        mlflow.log_artifact(reorder_path)
    
    return model


def main():
    """Main training pipeline."""
    # Load configuration
    config = load_config()
    
    # Set up MLflow
    mlflow.set_tracking_uri(config['mlflow']['tracking_uri'])
    mlflow.set_experiment(config['mlflow']['experiment_name'])
    
    # Generate or load data
    data_path = Path("data/raw/inventory_data.csv")
    if not data_path.exists():
        print("Generating sample inventory data...")
        df = generate_sample_inventory_data(
            n_items=100,
            n_days=365,
            output_path=str(data_path)
        )
    else:
        print("Loading inventory data...")
        df = load_inventory_data(str(data_path))
    
    # Preprocess data
    print("Preprocessing data...")
    df_processed = preprocess_inventory_data(df)
    
    # Save processed data
    processed_path = Path(config['data']['processed_data_path']) / "inventory_processed.csv"
    ensure_dir(processed_path.parent)
    df_processed.to_csv(processed_path, index=False)
    
    # Start MLflow run
    with mlflow.start_run(run_name=f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
        # Log data info
        mlflow.log_param("n_items", df['item_id'].nunique())
        mlflow.log_param("n_days", (df['date'].max() - df['date'].min()).days)
        mlflow.log_param("total_records", len(df))
        
        # Train models
        print("Training demand forecast model...")
        demand_model = train_demand_forecast_model(df_processed, config)
        
        print("Training anomaly detection model...")
        anomaly_model = train_anomaly_detection_model(df_processed, config)
        
        print("Training reorder optimization model...")
        reorder_model = train_reorder_optimization_model(df_processed, config)
        
        print("Training completed successfully!")
        print(f"MLflow tracking URI: {mlflow.get_tracking_uri()}")
        print(f"Experiment: {mlflow.get_experiment_by_name(config['mlflow']['experiment_name']).experiment_id}")


if __name__ == "__main__":
    main()

