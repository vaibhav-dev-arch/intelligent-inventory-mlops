"""Anomaly detection models."""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib


class AnomalyDetectionModel:
    """Anomaly detection model for inventory data."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = None
        self.scaler = StandardScaler()
        self.model_type = config.get('model_type', 'isolation_forest')
        self.feature_cols = None
    
    def train(self, df: pd.DataFrame) -> None:
        """
        Train the anomaly detection model.
        
        Args:
            df: DataFrame with features for anomaly detection
        """
        # Select features
        self.feature_cols = [
            'sales', 'stock', 'price',
            'sales_rolling_mean_7', 'sales_rolling_std_7',
            'stock_ratio', 'sales_lag_1', 'sales_lag_7'
        ]
        
        # Filter to available columns
        available_cols = [col for col in self.feature_cols if col in df.columns]
        if not available_cols:
            raise ValueError("No valid features found in DataFrame")
        
        self.feature_cols = available_cols
        X = df[self.feature_cols].fillna(0)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        if self.model_type == 'isolation_forest':
            self.model = IsolationForest(
                contamination=self.config.get('contamination', 0.1),
                n_estimators=self.config.get('n_estimators', 100),
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_scaled)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Predict anomalies.
        
        Args:
            df: DataFrame with features
            
        Returns:
            Array of predictions (-1 for anomaly, 1 for normal)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        X = df[self.feature_cols].fillna(0)
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        """
        Get anomaly scores.
        
        Args:
            df: DataFrame with features
            
        Returns:
            Array of anomaly scores (lower = more anomalous)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        X = df[self.feature_cols].fillna(0)
        X_scaled = self.scaler.transform(X)
        scores = self.model.score_samples(X_scaled)
        
        # Convert to probability-like scores (0 = anomaly, 1 = normal)
        # Normalize scores to [0, 1]
        scores_normalized = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)
        
        return scores_normalized
    
    def save(self, path: str) -> None:
        """Save model to disk."""
        if self.model is None:
            raise ValueError("No model to save")
        
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'feature_cols': self.feature_cols,
            'model_type': self.model_type
        }, path)
    
    def load(self, path: str) -> None:
        """Load model from disk."""
        loaded = joblib.load(path)
        self.model = loaded['model']
        self.scaler = loaded['scaler']
        self.feature_cols = loaded['feature_cols']
        self.model_type = loaded['model_type']

