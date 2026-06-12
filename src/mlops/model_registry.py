"""Model registry for managing ML models."""
import os
import mlflow
import mlflow.sklearn
import mlflow.xgboost
from typing import Optional, Dict
from datetime import datetime
import json

class ModelRegistry:
    """Model registry using MLflow."""
    
    def __init__(self, tracking_uri: Optional[str] = None):
        """Initialize model registry."""
        if tracking_uri:
            mlflow.set_tracking_uri(tracking_uri)
        else:
            # Try to get from environment
            tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
            mlflow.set_tracking_uri(tracking_uri)
        
        self.tracking_uri = mlflow.get_tracking_uri()
        self.experiment_name = os.getenv("MLFLOW_EXPERIMENT_NAME", "inventory_forecasting")
        
        # Create or get experiment
        try:
            self.experiment_id = mlflow.create_experiment(self.experiment_name)
        except Exception:
            self.experiment_id = mlflow.get_experiment_by_name(self.experiment_name).experiment_id
    
    def log_model(
        self,
        model,
        model_type: str,
        item_id: int,
        metrics: Dict,
        params: Optional[Dict] = None,
        artifacts: Optional[Dict] = None
    ) -> str:
        """Log a model to MLflow."""
        with mlflow.start_run(experiment_id=self.experiment_id) as run:
            # Log parameters
            if params:
                mlflow.log_params(params)
            
            # Log metrics
            mlflow.log_metrics(metrics)
            
            # Log model
            if model_type == "xgboost":
                mlflow.xgboost.log_model(model, "model")
            elif model_type == "prophet":
                mlflow.sklearn.log_model(model, "model")
            else:
                mlflow.sklearn.log_model(model, "model")
            
            # Log artifacts
            if artifacts:
                for name, path in artifacts.items():
                    mlflow.log_artifact(path, name)
            
            # Log metadata
            mlflow.set_tags({
                "model_type": model_type,
                "item_id": str(item_id),
                "experiment": self.experiment_name
            })
            
            run_id = run.info.run_id
        
        return run_id
    
    def get_latest_model(self, item_id: int, model_type: str) -> Optional[str]:
        """Get the latest model for an item."""
        try:
            # Search for runs with matching tags
            runs = mlflow.search_runs(
                experiment_ids=[self.experiment_id],
                filter_string=f"tags.item_id = '{item_id}' AND tags.model_type = '{model_type}'",
                order_by=["start_time DESC"],
                max_results=1
            )
            
            if runs.empty:
                return None
            
            run_id = runs.iloc[0]['run_id']
            model_uri = f"runs:/{run_id}/model"
            
            # Download model to local path
            local_path = f"models/deployed/item_{item_id}_{model_type}_latest"
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            mlflow.sklearn.load_model(model_uri, dst_path=local_path)
            
            return local_path
        except Exception as e:
            print(f"Error loading model: {e}")
            return None
    
    def get_latest_version(self, item_id: int, model_type: str) -> Optional[str]:
        """Get the latest model version for an item."""
        try:
            runs = mlflow.search_runs(
                experiment_ids=[self.experiment_id],
                filter_string=f"tags.item_id = '{item_id}' AND tags.model_type = '{model_type}'",
                order_by=["start_time DESC"],
                max_results=1
            )
            
            if runs.empty:
                return None
            
            return runs.iloc[0]['run_id']
        except Exception:
            return None
    
    def list_models(self, item_id: Optional[int] = None) -> list:
        """List all models in the registry."""
        try:
            filter_string = None
            if item_id:
                filter_string = f"tags.item_id = '{item_id}'"
            
            runs = mlflow.search_runs(
                experiment_ids=[self.experiment_id],
                filter_string=filter_string,
                order_by=["start_time DESC"]
            )
            
            models = []
            for _, run in runs.iterrows():
                models.append({
                    'run_id': run['run_id'],
                    'item_id': run.get('tags.item_id'),
                    'model_type': run.get('tags.model_type'),
                    'start_time': run['start_time'],
                    'metrics': {
                        k.replace('metrics.', ''): v
                        for k, v in run.items()
                        if k.startswith('metrics.')
                    }
                })
            
            return models
        except Exception as e:
            print(f"Error listing models: {e}")
            return []

