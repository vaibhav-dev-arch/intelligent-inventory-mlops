"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class InventoryItemBase(BaseModel):
    """Base schema for inventory items."""
    name: str = Field(..., description="Item name")
    sku: str = Field(..., description="Stock Keeping Unit")
    category: str = Field(..., description="Item category")
    current_stock: int = Field(..., ge=0, description="Current stock quantity")
    min_stock: int = Field(..., ge=0, description="Minimum stock threshold")
    max_stock: int = Field(..., ge=0, description="Maximum stock capacity")
    unit_price: float = Field(..., gt=0, description="Unit price")
    supplier: Optional[str] = Field(None, description="Supplier name")
    location: Optional[str] = Field(None, description="Warehouse location")

class InventoryItemCreate(InventoryItemBase):
    """Schema for creating inventory items."""
    pass

class InventoryItemUpdate(BaseModel):
    """Schema for updating inventory items."""
    name: Optional[str] = None
    category: Optional[str] = None
    current_stock: Optional[int] = Field(None, ge=0)
    min_stock: Optional[int] = Field(None, ge=0)
    max_stock: Optional[int] = Field(None, ge=0)
    unit_price: Optional[float] = Field(None, gt=0)
    supplier: Optional[str] = None
    location: Optional[str] = None

class InventoryItem(InventoryItemBase):
    """Schema for inventory item response."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class SalesRecordBase(BaseModel):
    """Base schema for sales records."""
    item_id: int
    quantity: int = Field(..., gt=0)
    sale_date: datetime
    price: float = Field(..., gt=0)

class SalesRecordCreate(SalesRecordBase):
    """Schema for creating sales records."""
    pass

class SalesRecord(SalesRecordBase):
    """Schema for sales record response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ForecastRequest(BaseModel):
    """Schema for forecast request."""
    item_id: int
    horizon_days: int = Field(30, ge=1, le=365)

class ForecastResponse(BaseModel):
    """Schema for forecast response."""
    item_id: int
    item_name: str
    forecast_date: datetime
    predictions: List[dict] = Field(..., description="List of date-value predictions")
    confidence_intervals: Optional[List[dict]] = None
    model_version: str
    metrics: Optional[dict] = None

class OptimizationRequest(BaseModel):
    """Schema for optimization request."""
    item_ids: Optional[List[int]] = None  # None means all items

class OptimizationResponse(BaseModel):
    """Schema for optimization response."""
    recommendations: List[dict] = Field(..., description="List of optimization recommendations")
    total_cost_impact: float
    generated_at: datetime

class HealthCheck(BaseModel):
    """Schema for health check response."""
    status: str
    database: str
    mlflow: str
    timestamp: datetime

