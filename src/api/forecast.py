"""Forecast API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import pandas as pd

from src.utils.database import get_db
from src.utils.schemas import ForecastRequest, ForecastResponse
from src.utils.models import InventoryItem as InventoryItemModel, SalesRecord as SalesRecordModel
from src.models.demand_forecaster import DemandForecaster
from src.mlops.model_registry import ModelRegistry

router = APIRouter()

@router.get("/forecast/{item_id}", response_model=ForecastResponse)
async def get_forecast(
    item_id: int,
    horizon_days: int = 30,
    model_type: str = "xgboost",
    db: Session = Depends(get_db)
):
    """Get demand forecast for a specific inventory item."""
    # Get inventory item
    item = db.query(InventoryItemModel).filter(InventoryItemModel.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID {item_id} not found"
        )
    
    # Get sales records
    sales_records = db.query(SalesRecordModel).filter(
        SalesRecordModel.item_id == item_id
    ).order_by(SalesRecordModel.sale_date).all()
    
    if len(sales_records) < 30:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient sales data for item {item_id}. Need at least 30 records."
        )
    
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
    
    # Load or train model
    model_registry = ModelRegistry()
    forecaster = DemandForecaster(model_type=model_type)
    
    # Try to load existing model, otherwise train new one
    try:
        model_path = model_registry.get_latest_model(item_id, model_type)
        if model_path:
            forecaster.forecaster.load(model_path)
        else:
            forecaster.train(sales_data)
    except Exception:
        forecaster.train(sales_data)
    
    # Generate forecast
    forecast_result = forecaster.forecast(sales_data, horizon_days=horizon_days)
    
    return ForecastResponse(
        item_id=item_id,
        item_name=item.name,
        forecast_date=datetime.now(),
        predictions=forecast_result['predictions'],
        confidence_intervals=[
            {
                'date': pred['date'],
                'lower': pred.get('confidence_lower'),
                'upper': pred.get('confidence_upper')
            }
            for pred in forecast_result['predictions']
        ],
        model_version=model_registry.get_latest_version(item_id, model_type) or "1.0.0",
        metrics=None
    )

@router.post("/forecast/batch")
async def get_batch_forecast(
    item_ids: List[int],
    horizon_days: int = 30,
    model_type: str = "xgboost",
    db: Session = Depends(get_db)
):
    """Get demand forecasts for multiple inventory items."""
    results = []
    for item_id in item_ids:
        try:
            forecast = await get_forecast(item_id, horizon_days, model_type, db)
            results.append(forecast.dict())
        except HTTPException as e:
            results.append({
                'item_id': item_id,
                'error': e.detail
            })
    
    return results

