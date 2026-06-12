"""SQLAlchemy database models."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.utils.database import Base

class InventoryItem(Base):
    """Inventory item model."""
    __tablename__ = "inventory_items"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    sku = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    current_stock = Column(Integer, nullable=False, default=0)
    min_stock = Column(Integer, nullable=False, default=0)
    max_stock = Column(Integer, nullable=False, default=1000)
    unit_price = Column(Float, nullable=False)
    supplier = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    sales_records = relationship("SalesRecord", back_populates="item", cascade="all, delete-orphan")
    forecasts = relationship("Forecast", back_populates="item", cascade="all, delete-orphan")

class SalesRecord(Base):
    """Sales record model."""
    __tablename__ = "sales_records"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    sale_date = Column(DateTime(timezone=True), nullable=False, index=True)
    price = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    item = relationship("InventoryItem", back_populates="sales_records")

class Forecast(Base):
    """Forecast model for storing predictions."""
    __tablename__ = "forecasts"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=False, index=True)
    forecast_date = Column(DateTime(timezone=True), nullable=False, index=True)
    predicted_demand = Column(Float, nullable=False)
    confidence_lower = Column(Float, nullable=True)
    confidence_upper = Column(Float, nullable=True)
    model_version = Column(String(100), nullable=False)
    model_type = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    item = relationship("InventoryItem", back_populates="forecasts")

class ModelMetadata(Base):
    """Model metadata for tracking deployed models."""
    __tablename__ = "model_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    model_type = Column(String(50), nullable=False, index=True)
    model_version = Column(String(100), nullable=False, unique=True, index=True)
    mlflow_run_id = Column(String(100), nullable=True)
    is_active = Column(Integer, default=1, index=True)  # 1 for active, 0 for inactive
    performance_metrics = Column(Text, nullable=True)  # JSON string
    trained_at = Column(DateTime(timezone=True), nullable=False)
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

