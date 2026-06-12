"""Inventory management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from src.utils.database import get_db
from src.utils.schemas import (
    InventoryItem, InventoryItemCreate, InventoryItemUpdate
)
from src.utils.models import InventoryItem as InventoryItemModel

router = APIRouter()

@router.get("/inventory", response_model=List[InventoryItem])
async def get_inventory_items(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all inventory items with optional filtering."""
    query = db.query(InventoryItemModel)
    
    if category:
        query = query.filter(InventoryItemModel.category == category)
    
    items = query.offset(skip).limit(limit).all()
    return items

@router.get("/inventory/low-stock", response_model=List[InventoryItem])
async def get_low_stock_items(
    threshold: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get inventory items that are below minimum stock threshold."""
    query = db.query(InventoryItemModel).filter(
        InventoryItemModel.current_stock <= InventoryItemModel.min_stock
    )
    
    if threshold:
        query = query.filter(InventoryItemModel.current_stock <= threshold)
    
    items = query.all()
    return items

@router.get("/inventory/{item_id}", response_model=InventoryItem)
async def get_inventory_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific inventory item by ID."""
    item = db.query(InventoryItemModel).filter(InventoryItemModel.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID {item_id} not found"
        )
    return item

@router.post("/inventory", response_model=InventoryItem, status_code=status.HTTP_201_CREATED)
async def create_inventory_item(
    item: InventoryItemCreate,
    db: Session = Depends(get_db)
):
    """Create a new inventory item."""
    # Check if SKU already exists
    existing_item = db.query(InventoryItemModel).filter(
        InventoryItemModel.sku == item.sku
    ).first()
    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Inventory item with SKU {item.sku} already exists"
        )
    
    db_item = InventoryItemModel(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/inventory/{item_id}", response_model=InventoryItem)
async def update_inventory_item(
    item_id: int,
    item_update: InventoryItemUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing inventory item."""
    db_item = db.query(InventoryItemModel).filter(InventoryItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID {item_id} not found"
        )
    
    # Update only provided fields
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db_item.updated_at = datetime.now()
    db.commit()
    db.refresh(db_item)
    return db_item

@router.delete("/inventory/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_inventory_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an inventory item."""
    db_item = db.query(InventoryItemModel).filter(InventoryItemModel.id == item_id).first()
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Inventory item with ID {item_id} not found"
        )
    
    db.delete(db_item)
    db.commit()
    return None

