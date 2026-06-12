"""FastAPI application main file."""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from src.utils.database import get_db, engine, Base
from src.utils.schemas import (
    InventoryItem, InventoryItemCreate, InventoryItemUpdate,
    SalesRecord, SalesRecordCreate,
    ForecastRequest, ForecastResponse,
    OptimizationRequest, OptimizationResponse,
    HealthCheck
)
from src.utils.models import InventoryItem as InventoryItemModel, SalesRecord as SalesRecordModel
from src.api import inventory, forecast, optimize

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Intelligent Inventory Management System",
    description="MLOps-based inventory management with demand forecasting",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(inventory.router, prefix="/api/v1", tags=["inventory"])
app.include_router(forecast.router, prefix="/api/v1", tags=["forecast"])
app.include_router(optimize.router, prefix="/api/v1", tags=["optimization"])

@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Intelligent Inventory Management System API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthCheck, tags=["health"])
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    try:
        # Check database
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    
    # Check MLflow (simplified - in production, check actual connection)
    try:
        import mlflow
        mlflow_status = "healthy"
    except Exception:
        mlflow_status = "unhealthy"
    
    overall_status = "healthy" if db_status == "healthy" else "degraded"
    
    return HealthCheck(
        status=overall_status,
        database=db_status,
        mlflow=mlflow_status,
        timestamp=datetime.now()
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
