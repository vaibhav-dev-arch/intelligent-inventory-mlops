"""Demand forecasting models."""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import pickle
import os

class BaseForecaster:
    """Base class for forecasters."""
    
    def __init__(self, model_type: str):
        self.model_type = model_type
        self.model = None
        self.is_trained = False
    
    def train(self, X: pd.DataFrame, y: pd.Series, **kwargs):
        """Train the model."""
        raise NotImplementedError
    
    def predict(self, X: pd.DataFrame, **kwargs) -> np.ndarray:
        """Make predictions."""
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        raise NotImplementedError
    
    def save(self, filepath: str):
        """Save the model."""
        with open(filepath, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load(self, filepath: str):
        """Load the model."""
        with open(filepath, 'rb') as f:
            self.model = pickle.load(f)
        self.is_trained = True

class XGBoostForecaster(BaseForecaster):
    """XGBoost-based demand forecaster."""
    
    def __init__(self, **params):
        super().__init__("xgboost")
        try:
            import xgboost as xgb
            self.xgb = xgb
        except ImportError:
            raise ImportError("XGBoost is required. Install with: pip install xgboost")
        
        self.params = {
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            **params
        }
    
    def train(self, X: pd.DataFrame, y: pd.Series, **kwargs):
        """Train XGBoost model."""
        self.model = self.xgb.XGBRegressor(**self.params)
        self.model.fit(X, y)
        self.is_trained = True
    
    def predict(self, X: pd.DataFrame, **kwargs) -> np.ndarray:
        """Make predictions."""
        return self.model.predict(X)

class ProphetForecaster(BaseForecaster):
    """Prophet-based demand forecaster."""
    
    def __init__(self, **params):
        super().__init__("prophet")
        try:
            from prophet import Prophet
            self.Prophet = Prophet
        except ImportError:
            raise ImportError("Prophet is required. Install with: pip install prophet")
        
        self.params = {
            'yearly_seasonality': True,
            'weekly_seasonality': True,
            'daily_seasonality': False,
            'seasonality_mode': 'multiplicative',
            **params
        }
    
    def train(self, X: pd.DataFrame, y: pd.Series, **kwargs):
        """Train Prophet model."""
        # Prophet expects 'ds' (date) and 'y' (target) columns
        df = pd.DataFrame({
            'ds': X.index if isinstance(X.index, pd.DatetimeIndex) else pd.to_datetime(X['date']),
            'y': y.values
        })
        
        self.model = self.Prophet(**self.params)
        self.model.fit(df)
        self.is_trained = True
    
    def predict(self, X: pd.DataFrame, periods: int = 30, **kwargs) -> pd.DataFrame:
        """Make predictions with Prophet."""
        if periods:
            future = self.model.make_future_dataframe(periods=periods)
        else:
            future = pd.DataFrame({
                'ds': pd.to_datetime(X['date']) if 'date' in X.columns else X.index
            })
        
        forecast = self.model.predict(future)
        return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

class LinearRegressionForecaster(BaseForecaster):
    """Linear regression-based demand forecaster."""
    
    def __init__(self, **params):
        super().__init__("linear_regression")
        from sklearn.linear_model import LinearRegression
        self.LinearRegression = LinearRegression
        self.params = params
    
    def train(self, X: pd.DataFrame, y: pd.Series, **kwargs):
        """Train linear regression model."""
        self.model = self.LinearRegression(**self.params)
        self.model.fit(X, y)
        self.is_trained = True
    
    def predict(self, X: pd.DataFrame, **kwargs) -> np.ndarray:
        """Make predictions."""
        return self.model.predict(X)

class DemandForecaster:
    """Main demand forecasting interface."""
    
    def __init__(self, model_type: str = "xgboost", **model_params):
        """Initialize forecaster with specified model type."""
        self.model_type = model_type
        if model_type == "xgboost":
            self.forecaster = XGBoostForecaster(**model_params)
        elif model_type == "prophet":
            self.forecaster = ProphetForecaster(**model_params)
        elif model_type == "linear_regression":
            self.forecaster = LinearRegressionForecaster(**model_params)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def prepare_features(self, sales_data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare features from sales data."""
        df = sales_data.copy()
        
        # Ensure date column
        if 'date' not in df.columns and not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("Sales data must have a date column or datetime index")
        
        if not isinstance(df.index, pd.DatetimeIndex):
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
        
        # Sort by date
        df = df.sort_index()
        
        # Create time-based features
        df['day_of_week'] = df.index.dayofweek
        df['day_of_month'] = df.index.day
        df['month'] = df.index.month
        df['quarter'] = df.index.quarter
        df['year'] = df.index.year
        
        # Create lag features
        for lag in [1, 7, 30]:
            df[f'lag_{lag}'] = df['quantity'].shift(lag)
        
        # Create rolling statistics
        for window in [7, 30]:
            df[f'rolling_mean_{window}'] = df['quantity'].rolling(window=window).mean()
            df[f'rolling_std_{window}'] = df['quantity'].rolling(window=window).std()
        
        # Drop NaN rows
        df = df.dropna()
        
        # Separate features and target
        feature_cols = [col for col in df.columns if col != 'quantity']
        X = df[feature_cols]
        y = df['quantity']
        
        return X, y
    
    def train(self, sales_data: pd.DataFrame, **kwargs):
        """Train the forecaster."""
        X, y = self.prepare_features(sales_data)
        self.forecaster.train(X, y, **kwargs)
    
    def forecast(self, sales_data: pd.DataFrame, horizon_days: int = 30) -> Dict:
        """Generate forecast for specified horizon."""
        if not self.forecaster.is_trained:
            self.train(sales_data)
        
        # For Prophet, we can generate future dates directly
        if self.model_type == "prophet":
            forecast_df = self.forecaster.predict(sales_data, periods=horizon_days)
            predictions = [
                {
                    'date': row['ds'].isoformat(),
                    'predicted_demand': float(row['yhat']),
                    'confidence_lower': float(row['yhat_lower']),
                    'confidence_upper': float(row['yhat_upper'])
                }
                for _, row in forecast_df.tail(horizon_days).iterrows()
            ]
        else:
            # For other models, we need to create future feature vectors
            last_date = sales_data.index[-1] if isinstance(sales_data.index, pd.DatetimeIndex) else pd.to_datetime(sales_data['date']).max()
            future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=horizon_days, freq='D')
            
            # Create future features (simplified - in production, use proper feature engineering)
            X, _ = self.prepare_features(sales_data)
            last_features = X.iloc[-1:].copy()
            
            predictions = []
            for date in future_dates:
                # Create features for future date
                future_features = last_features.copy()
                future_features.index = [date]
                future_features['day_of_week'] = date.dayofweek
                future_features['day_of_month'] = date.day
                future_features['month'] = date.month
                future_features['quarter'] = date.quarter
                future_features['year'] = date.year
                
                pred = self.forecaster.predict(future_features)[0]
                predictions.append({
                    'date': date.isoformat(),
                    'predicted_demand': float(pred),
                    'confidence_lower': float(pred * 0.8),  # Simplified
                    'confidence_upper': float(pred * 1.2)   # Simplified
                })
        
        return {
            'model_type': self.model_type,
            'horizon_days': horizon_days,
            'predictions': predictions,
            'generated_at': datetime.now().isoformat()
        }

