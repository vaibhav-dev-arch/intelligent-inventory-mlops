"""Data loading utilities."""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, List
from datetime import datetime, timedelta


def generate_sample_inventory_data(
    n_items: int = 100,
    n_days: int = 365,
    output_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Generate sample inventory data for testing and demonstration.
    
    Args:
        n_items: Number of inventory items
        n_days: Number of days of historical data
        output_path: Optional path to save the data
        
    Returns:
        DataFrame with inventory data
    """
    np.random.seed(42)
    
    # Generate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=n_days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    data = []
    
    for item_id in range(1, n_items + 1):
        # Generate base demand with seasonality
        base_demand = np.random.uniform(10, 100)
        trend = np.linspace(0, 0.1, len(dates))
        seasonality = np.sin(2 * np.pi * np.arange(len(dates)) / 365.25) * 0.2
        
        for i, date in enumerate(dates):
            # Calculate demand with trend and seasonality
            demand = base_demand * (1 + trend[i] + seasonality[i])
            demand = max(0, np.random.normal(demand, demand * 0.1))
            
            # Generate sales (some days have no sales)
            sales = np.random.poisson(demand) if np.random.random() > 0.1 else 0
            
            # Generate stock level
            stock = max(0, np.random.normal(500, 100))
            
            # Generate price
            price = np.random.uniform(10, 200)
            
            # Generate category
            category = np.random.choice(['Electronics', 'Clothing', 'Food', 'Books', 'Toys'])
            
            data.append({
                'date': date,
                'item_id': f'ITEM_{item_id:03d}',
                'item_name': f'Product {item_id}',
                'category': category,
                'sales': int(sales),
                'stock': int(stock),
                'price': round(price, 2),
                'demand': round(demand, 2),
                'lead_time_days': np.random.choice([3, 5, 7, 10, 14]),
            })
    
    df = pd.DataFrame(data)
    
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
    
    return df


def load_inventory_data(file_path: str) -> pd.DataFrame:
    """
    Load inventory data from CSV file.
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        DataFrame with inventory data
    """
    df = pd.read_csv(file_path)
    df['date'] = pd.to_datetime(df['date'])
    return df


def preprocess_inventory_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocess inventory data for ML models.
    
    Args:
        df: Raw inventory DataFrame
        
    Returns:
        Preprocessed DataFrame
    """
    df = df.copy()
    
    # Sort by date
    df = df.sort_values(['item_id', 'date'])
    
    # Create time-based features
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_of_year'] = df['date'].dt.dayofyear
    df['week'] = df['date'].dt.isocalendar().week
    df['quarter'] = df['date'].dt.quarter
    
    # Create lag features
    df['sales_lag_1'] = df.groupby('item_id')['sales'].shift(1)
    df['sales_lag_7'] = df.groupby('item_id')['sales'].shift(7)
    df['sales_lag_30'] = df.groupby('item_id')['sales'].shift(30)
    
    # Create rolling statistics
    df['sales_rolling_mean_7'] = df.groupby('item_id')['sales'].transform(
        lambda x: x.rolling(window=7, min_periods=1).mean()
    )
    df['sales_rolling_mean_30'] = df.groupby('item_id')['sales'].transform(
        lambda x: x.rolling(window=30, min_periods=1).mean()
    )
    df['sales_rolling_std_7'] = df.groupby('item_id')['sales'].transform(
        lambda x: x.rolling(window=7, min_periods=1).std()
    )
    
    # Create stock-related features
    df['stock_ratio'] = df['stock'] / (df['sales_rolling_mean_30'] + 1)
    df['stockout_risk'] = (df['stock'] < df['sales_rolling_mean_7'] * 7).astype(int)
    
    # Create category encoding
    df['category_encoded'] = pd.Categorical(df['category']).codes
    
    # Fill NaN values
    df = df.fillna(method='bfill').fillna(0)
    
    return df

