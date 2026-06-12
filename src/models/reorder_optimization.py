"""Reorder point optimization models."""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from scipy import stats
import joblib


class ReorderOptimizationModel:
    """Model for calculating optimal reorder points."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.service_level = config.get('service_level', 0.95)
        self.lead_time_days = config.get('lead_time_days', 7)
        self.safety_stock_multiplier = config.get('safety_stock_multiplier', 1.5)
    
    def calculate_reorder_point(
        self,
        avg_demand: float,
        demand_std: float,
        lead_time_days: Optional[int] = None,
        current_stock: Optional[float] = None
    ) -> Dict[str, float]:
        """
        Calculate optimal reorder point using statistical methods.
        
        Args:
            avg_demand: Average daily demand
            demand_std: Standard deviation of daily demand
            lead_time_days: Lead time in days (uses config if None)
            current_stock: Current stock level
            
        Returns:
            Dictionary with reorder point, safety stock, and recommendations
        """
        if lead_time_days is None:
            lead_time_days = self.lead_time_days
        
        # Calculate lead time demand
        lead_time_demand = avg_demand * lead_time_days
        lead_time_demand_std = demand_std * np.sqrt(lead_time_days)
        
        # Calculate safety stock using service level
        z_score = stats.norm.ppf(self.service_level)
        safety_stock = z_score * lead_time_demand_std * self.safety_stock_multiplier
        
        # Calculate reorder point
        reorder_point = lead_time_demand + safety_stock
        
        # Calculate economic order quantity (EOQ) - simplified
        # EOQ = sqrt(2 * annual_demand * ordering_cost / holding_cost)
        # Using simplified version
        annual_demand = avg_demand * 365
        eoq = np.sqrt(2 * annual_demand * 50 / (avg_demand * 0.1))  # Simplified EOQ
        
        result = {
            'reorder_point': max(0, round(reorder_point, 2)),
            'safety_stock': max(0, round(safety_stock, 2)),
            'lead_time_demand': round(lead_time_demand, 2),
            'eoq': max(0, round(eoq, 2)),
            'service_level': self.service_level
        }
        
        # Add recommendation if current stock is provided
        if current_stock is not None:
            result['current_stock'] = current_stock
            result['should_reorder'] = current_stock <= reorder_point
            result['reorder_quantity'] = max(0, round(eoq - current_stock, 2)) if current_stock <= reorder_point else 0
        
        return result
    
    def calculate_for_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate reorder points for all items in DataFrame.
        
        Args:
            df: DataFrame with inventory data
            
        Returns:
            DataFrame with reorder recommendations
        """
        results = []
        
        for item_id in df['item_id'].unique():
            item_data = df[df['item_id'] == item_id].copy()
            
            # Calculate statistics
            avg_demand = item_data['sales'].mean()
            demand_std = item_data['sales'].std()
            current_stock = item_data['stock'].iloc[-1] if len(item_data) > 0 else 0
            lead_time = item_data['lead_time_days'].iloc[0] if 'lead_time_days' in item_data.columns else self.lead_time_days
            
            # Calculate reorder point
            reorder_info = self.calculate_reorder_point(
                avg_demand=avg_demand,
                demand_std=demand_std,
                lead_time_days=lead_time,
                current_stock=current_stock
            )
            
            results.append({
                'item_id': item_id,
                **reorder_info
            })
        
        return pd.DataFrame(results)
    
    def save(self, path: str) -> None:
        """Save model configuration to disk."""
        joblib.dump({
            'service_level': self.service_level,
            'lead_time_days': self.lead_time_days,
            'safety_stock_multiplier': self.safety_stock_multiplier
        }, path)
    
    def load(self, path: str) -> None:
        """Load model configuration from disk."""
        loaded = joblib.load(path)
        self.service_level = loaded['service_level']
        self.lead_time_days = loaded['lead_time_days']
        self.safety_stock_multiplier = loaded['safety_stock_multiplier']

