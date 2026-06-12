"""Inventory optimization API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import pandas as pd

from src.utils.database import get_db
from src.utils.schemas import OptimizationRequest, OptimizationResponse
from src.utils.models import InventoryItem as InventoryItemModel, SalesRecord as SalesRecordModel
from src.models.demand_forecaster import DemandForecaster
from src.mlops.model_registry import ModelRegistry

router = APIRouter()

@router.post("/optimize", response_model=OptimizationResponse)
async def optimize_inventory(
    request: OptimizationRequest,
    db: Session = Depends(get_db)
):
    """Get inventory optimization recommendations."""
    # Get items to optimize
    if request.item_ids:
        items = db.query(InventoryItemModel).filter(
            InventoryItemModel.id.in_(request.item_ids)
        ).all()
    else:
        items = db.query(InventoryItemModel).all()
    
    if not items:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No inventory items found"
        )
    
    recommendations = []
    total_cost_impact = 0.0
    model_registry = ModelRegistry()
    
    for item in items:
        # Get sales records
        sales_records = db.query(SalesRecordModel).filter(
            SalesRecordModel.item_id == item.id
        ).order_by(SalesRecordModel.sale_date).all()
        
        if len(sales_records) < 30:
            recommendations.append({
                'item_id': item.id,
                'item_name': item.name,
                'recommendation': 'insufficient_data',
                'message': 'Need at least 30 sales records for optimization',
                'current_stock': item.current_stock,
                'suggested_stock': None,
                'cost_impact': 0.0
            })
            continue
        
        # Prepare sales data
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
        
        # Generate forecast
        forecaster = DemandForecaster(model_type="xgboost")
        try:
            model_path = model_registry.get_latest_model(item.id, "xgboost")
            if model_path:
                forecaster.forecaster.load(model_path)
            else:
                forecaster.train(sales_data)
        except Exception:
            forecaster.train(sales_data)
        
        forecast_result = forecaster.forecast(sales_data, horizon_days=30)
        
        # Calculate average predicted demand
        avg_demand = sum(
            pred['predicted_demand'] for pred in forecast_result['predictions']
        ) / len(forecast_result['predictions'])
        
        # Calculate optimal stock level (safety stock + average demand)
        safety_stock = avg_demand * 0.2  # 20% safety margin
        optimal_stock = int(avg_demand * 30 + safety_stock)  # 30 days of stock
        
        # Ensure optimal stock is within min/max bounds
        optimal_stock = max(item.min_stock, min(optimal_stock, item.max_stock))
        
        # Calculate cost impact
        stock_diff = optimal_stock - item.current_stock
        cost_impact = stock_diff * item.unit_price
        total_cost_impact += cost_impact
        
        # Determine recommendation
        if item.current_stock < item.min_stock:
            recommendation = 'reorder_urgent'
            message = f'Stock is below minimum threshold. Reorder {optimal_stock - item.current_stock} units.'
        elif item.current_stock < optimal_stock * 0.8:
            recommendation = 'reorder'
            message = f'Stock is below optimal level. Consider reordering {optimal_stock - item.current_stock} units.'
        elif item.current_stock > optimal_stock * 1.2:
            recommendation = 'reduce_stock'
            message = f'Stock is above optimal level. Consider reducing by {item.current_stock - optimal_stock} units.'
        else:
            recommendation = 'maintain'
            message = 'Stock level is optimal. Maintain current level.'
        
        recommendations.append({
            'item_id': item.id,
            'item_name': item.name,
            'sku': item.sku,
            'recommendation': recommendation,
            'message': message,
            'current_stock': item.current_stock,
            'suggested_stock': optimal_stock,
            'min_stock': item.min_stock,
            'max_stock': item.max_stock,
            'predicted_demand_30d': avg_demand * 30,
            'cost_impact': cost_impact,
            'unit_price': item.unit_price
        })
    
    return OptimizationResponse(
        recommendations=recommendations,
        total_cost_impact=total_cost_impact,
        generated_at=datetime.now()
    )

