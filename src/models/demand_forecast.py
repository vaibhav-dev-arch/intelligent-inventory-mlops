"""Demand forecasting models."""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from prophet import Prophet
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import joblib


class DemandForecastModel:
    """Base class for demand forecasting models."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = None
        self.model_type = config.get('model_type', 'prophet')
    
    def train(self, df: pd.DataFrame, item_id: Optional[str] = None) -> None:
        """
        Train the demand forecasting model.
        
        Args:
            df: DataFrame with columns ['ds', 'y'] for Prophet or features for other models
            item_id: Optional item ID for item-specific models
        """
        if self.model_type == 'prophet':
            self._train_prophet(df)
        elif self.model_type == 'xgboost':
            self._train_xgboost(df)
        elif self.model_type == 'random_forest':
            self._train_random_forest(df)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def _train_prophet(self, df: pd.DataFrame) -> None:
        """Train Prophet model."""
        model = Prophet(
            seasonality_mode=self.config.get('seasonality_mode', 'multiplicative'),
            yearly_seasonality=self.config.get('yearly_seasonality', True),
            weekly_seasonality=self.config.get('weekly_seasonality', True),
            daily_seasonality=self.config.get('daily_seasonality', False),
        )
        model.fit(df)
        self.model = model
    
    def _train_xgboost(self, df: pd.DataFrame) -> None:
        """Train XGBoost model."""
        # Separate features and target
        feature_cols = [col for col in df.columns if col not in ['y', 'ds', 'date']]
        X = df[feature_cols]
        y = df['y']
        
        model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        model.fit(X, y)
        self.model = model
        self.feature_cols = feature_cols
    
    def _train_random_forest(self, df: pd.DataFrame) -> None:
        """Train Random Forest model."""
        from sklearn.ensemble import RandomForestRegressor
        
        feature_cols = [col for col in df.columns if col not in ['y', 'ds', 'date']]
        X = df[feature_cols]
        y = df['y']
        
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X, y)
        self.model = model
        self.feature_cols = feature_cols
    
    def predict(self, periods: int = 30, future_df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Make predictions.
        
        Args:
            periods: Number of periods to forecast
            future_df: Optional future DataFrame with features
            
        Returns:
            DataFrame with predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        if self.model_type == 'prophet':
            future = self.model.make_future_dataframe(periods=periods)
            forecast = self.model.predict(future)
            return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods)
        elif self.model_type in ['xgboost', 'random_forest']:
            if future_df is None:
                raise ValueError("future_df required for non-Prophet models")
            predictions = self.model.predict(future_df[self.feature_cols])
            result = pd.DataFrame({
                'ds': future_df.get('ds', range(len(predictions))),
                'yhat': predictions,
                'yhat_lower': predictions * 0.9,
                'yhat_upper': predictions * 1.1
            })
            return result
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def save(self, path: str) -> None:
        """Save model to disk."""
        if self.model is None:
            raise ValueError("No model to save")
        
        if self.model_type == 'prophet':
            joblib.dump(self.model, path)
        else:
            joblib.dump({
                'model': self.model,
                'feature_cols': self.feature_cols,
                'model_type': self.model_type
            }, path)
    
    def load(self, path: str) -> None:
        """Load model from disk."""
        loaded = joblib.load(path)
        
        if self.model_type == 'prophet':
            self.model = loaded
        else:
            self.model = loaded['model']
            self.feature_cols = loaded['feature_cols']
            self.model_type = loaded['model_type']

