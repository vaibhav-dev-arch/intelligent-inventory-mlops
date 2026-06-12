# Intelligent Inventory Management System - Complete Explanation

## 📹 System Overview Video Script

This document provides a comprehensive explanation of how the Intelligent Inventory Management System with MLOps works. It can be used as a video script or detailed guide.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Intelligent Inventory System                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│  │   FastAPI    │    │   Database   │    │   MLflow     │     │
│  │   REST API   │◄──►│  (SQLite/    │    │  Model       │     │
│  │              │    │  PostgreSQL) │    │  Registry    │     │
│  └──────────────┘    └──────────────┘    └──────────────┘     │
│         │                   │                   │              │
│         ▼                   ▼                   ▼              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│  │  Inventory   │    │  Sales       │    │  ML Models   │     │
│  │  Management  │    │  History     │    │  (XGBoost,   │     │
│  │              │    │              │    │   Prophet)   │     │
│  └──────────────┘    └──────────────┘    └──────────────┘     │
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│  │  Demand      │    │  Inventory   │    │  Model       │     │
│  │  Forecasting │    │  Optimization│    │  Monitoring  │     │
│  │              │    │              │    │              │     │
│  └──────────────┘    └──────────────┘    └──────────────┘     │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete System Workflow

### Phase 1: Data Collection & Storage

```
Sales Transactions → Database → Historical Data
     │
     │
     ▼
┌─────────────────────────────────────┐
│  SalesRecord Table                  │
│  - item_id                          │
│  - quantity                         │
│  - sale_date                        │
│  - price                            │
└─────────────────────────────────────┘
```

**How it works:**
1. Every sale is recorded in the `sales_records` table
2. Each record links to an inventory item
3. Historical data accumulates over time (minimum 30 days needed)
4. Data is stored with timestamps for time-series analysis

---

### Phase 2: Model Training Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                    MLOps Training Pipeline                    │
└─────────────────────────────────────────────────────────────┘

Step 1: Data Preparation
├─ Extract sales history for each item
├─ Create time-series features:
│  ├─ Lag features (previous 1, 7, 30 days)
│  ├─ Rolling statistics (7-day, 30-day averages)
│  ├─ Time-based features (day of week, month, quarter)
│  └─ Seasonal patterns
│
Step 2: Model Selection
├─ XGBoost (Gradient Boosting)
├─ Prophet (Time Series Forecasting)
└─ Linear Regression (Baseline)
│
Step 3: Training
├─ Split data: 80% train, 10% validation, 10% test
├─ Train each model type
├─ Hyperparameter tuning (optional)
└─ Cross-validation
│
Step 4: Evaluation
├─ Calculate metrics:
│  ├─ MAE (Mean Absolute Error)
│  ├─ MSE (Mean Squared Error)
│  ├─ RMSE (Root Mean Squared Error)
│  └─ MAPE (Mean Absolute Percentage Error)
│
Step 5: Model Registry (MLflow)
├─ Log model artifacts
├─ Log metrics and parameters
├─ Version control
└─ Store model metadata
│
Step 6: Model Deployment
├─ Save model checkpoints
├─ Mark as active model
└─ Ready for predictions
```

**Example Training Command:**
```bash
python src/training/train_models.py --config config/training_config.yaml
```

**What happens:**
1. System loads configuration from YAML file
2. For each inventory item with sufficient data (30+ sales records):
   - Extracts historical sales data
   - Creates features (lags, rolling stats, time features)
   - Trains XGBoost, Prophet, and Linear Regression models
   - Evaluates each model
   - Logs best model to MLflow
   - Saves model checkpoint

---

### Phase 3: Demand Forecasting

```
┌─────────────────────────────────────────────────────────────┐
│              Demand Forecasting Process                      │
└─────────────────────────────────────────────────────────────┘

Request: GET /api/v1/forecast/{item_id}?horizon_days=30
│
├─ Step 1: Load Item Data
│  └─ Retrieve inventory item from database
│
├─ Step 2: Load Sales History
│  └─ Get all sales records for the item (last 90+ days)
│
├─ Step 3: Feature Engineering
│  ├─ Create time-series features
│  ├─ Lag features (previous demand)
│  ├─ Rolling averages
│  └─ Seasonal indicators
│
├─ Step 4: Load Model
│  ├─ Check MLflow for latest model version
│  ├─ Load trained model (XGBoost/Prophet/Linear)
│  └─ If no model exists, train on-the-fly
│
├─ Step 5: Generate Forecast
│  ├─ For Prophet: Generate future dates directly
│  ├─ For XGBoost/Linear: Create future feature vectors
│  └─ Predict demand for next 30 days
│
└─ Step 6: Return Results
   ├─ Predicted demand for each day
   ├─ Confidence intervals (upper/lower bounds)
   ├─ Model version used
   └─ Forecast metadata
```

**Example Forecast Response:**
```json
{
  "item_id": 1,
  "item_name": "Product 1",
  "forecast_date": "2025-11-08T13:47:10",
  "predictions": [
    {
      "date": "2025-11-09",
      "predicted_demand": 15.2,
      "confidence_lower": 12.1,
      "confidence_upper": 18.3
    },
    {
      "date": "2025-11-10",
      "predicted_demand": 16.8,
      "confidence_lower": 13.4,
      "confidence_upper": 20.2
    }
    // ... 28 more days
  ],
  "model_version": "run_12345",
  "metrics": {
    "mae": 2.3,
    "mape": 12.5
  }
}
```

---

### Phase 4: Inventory Optimization

```
┌─────────────────────────────────────────────────────────────┐
│           Inventory Optimization Process                     │
└─────────────────────────────────────────────────────────────┘

Request: POST /api/v1/optimize
Body: {"item_ids": [1, 2, 3]}  // or null for all items
│
├─ Step 1: Get Items to Optimize
│  └─ Load inventory items from database
│
├─ Step 2: For Each Item:
│  │
│  ├─ Get Sales History
│  │  └─ Load last 90+ days of sales
│  │
│  ├─ Generate Forecast
│  │  ├─ Use trained model to predict next 30 days
│  │  └─ Calculate average daily demand
│  │
│  ├─ Calculate Optimal Stock Level
│  │  ├─ Average daily demand × 30 days
│  │  ├─ Add safety stock (20% buffer)
│  │  ├─ Ensure within min/max bounds
│  │  └─ Optimal = max(min_stock, min(calculated, max_stock))
│  │
│  ├─ Compare with Current Stock
│  │  ├─ If current < min_stock: URGENT REORDER
│  │  ├─ If current < optimal × 0.8: REORDER
│  │  ├─ If current > optimal × 1.2: REDUCE STOCK
│  │  └─ Else: MAINTAIN
│  │
│  └─ Calculate Cost Impact
│     └─ (optimal_stock - current_stock) × unit_price
│
└─ Step 3: Return Recommendations
   ├─ List of recommendations for each item
   ├─ Total cost impact
   └─ Action items
```

**Example Optimization Response:**
```json
{
  "recommendations": [
    {
      "item_id": 1,
      "item_name": "Product 1",
      "recommendation": "reorder",
      "message": "Stock is below optimal level. Consider reordering 50 units.",
      "current_stock": 100,
      "suggested_stock": 150,
      "predicted_demand_30d": 120,
      "cost_impact": 2421.70,
      "unit_price": 48.43
    }
  ],
  "total_cost_impact": 2421.70,
  "generated_at": "2025-11-08T13:47:10"
}
```

---

### Phase 5: Model Monitoring

```
┌─────────────────────────────────────────────────────────────┐
│              Model Monitoring Process                         │
└─────────────────────────────────────────────────────────────┘

Scheduled: Daily/Weekly (configurable)
│
├─ Drift Detection
│  ├─ Compare recent sales (last 30 days)
│  │  with historical sales (previous 30 days)
│  ├─ Calculate mean demand difference
│  ├─ If drift > threshold (10%): ALERT
│  └─ Flag for retraining
│
├─ Performance Monitoring
│  ├─ Compare forecasts with actual sales
│  ├─ Calculate metrics (MAE, MAPE, RMSE)
│  ├─ If MAPE > 20%: ALERT
│  └─ Flag for retraining
│
└─ Generate Report
   ├─ List models with drift
   ├─ List models with poor performance
   └─ Recommendations for retraining
```

**Monitoring Command:**
```bash
python monitoring/monitor_models.py
```

**Example Output:**
```
=== Model Monitoring Report ===
Generated at: 2025-11-08 13:47:10

=== Drift Detection ===
Models with drift detected: 2
  Item 5 (xgboost): Drift ratio: 15.23%
  Item 12 (prophet): Drift ratio: 12.45%

=== Performance Monitoring ===
Models with poor performance: 1
  Item 8 (xgboost): MAPE: 25.30%

=== Recommendations ===
Consider retraining models for:
  - Item 5: Product 5
  - Item 8: Product 8
  - Item 12: Product 12
```

---

## 🔍 Detailed Component Explanations

### 1. Database Models

**InventoryItem:**
- Stores product information
- Tracks current stock levels
- Defines min/max stock thresholds
- Links to sales records and forecasts

**SalesRecord:**
- Historical sales data
- Each record: item_id, quantity, sale_date, price
- Used for training and evaluation

**Forecast:**
- Stores generated predictions
- Links to inventory item
- Includes confidence intervals
- Tracks model version used

**ModelMetadata:**
- Tracks deployed models
- Stores performance metrics
- Manages model versions
- Tracks deployment status

### 2. ML Models Explained

#### XGBoost Forecaster
- **Type**: Gradient Boosting
- **Best for**: Complex patterns, non-linear relationships
- **Features**: Uses lag features, rolling stats, time features
- **Advantages**: Handles complex patterns, feature importance
- **Disadvantages**: Requires more data, slower training

#### Prophet Forecaster
- **Type**: Time Series Forecasting (Facebook Prophet)
- **Best for**: Seasonal patterns, long-term trends
- **Features**: Automatically detects seasonality
- **Advantages**: Handles missing data, holidays, trends
- **Disadvantages**: Less flexible for complex features

#### Linear Regression Forecaster
- **Type**: Linear Model
- **Best for**: Baseline, simple patterns
- **Features**: Basic time features
- **Advantages**: Fast, interpretable
- **Disadvantages**: Limited to linear relationships

### 3. MLOps Pipeline

**MLflow Integration:**
```
┌─────────────────────────────────────┐
│         MLflow Model Registry        │
├─────────────────────────────────────┤
│                                      │
│  Experiments                         │
│  ├─ inventory_forecasting           │
│  │  ├─ Run 1: Item 1, XGBoost       │
│  │  │  ├─ Metrics: MAE=2.3         │
│  │  │  ├─ Parameters: n_estimators=100
│  │  │  └─ Model Artifact            │
│  │  ├─ Run 2: Item 1, Prophet     │
│  │  └─ Run 3: Item 2, XGBoost     │
│                                      │
│  Model Registry                      │
│  ├─ Latest models per item          │
│  ├─ Version tracking                │
│  └─ Performance comparison           │
│                                      │
└─────────────────────────────────────┘
```

**Benefits:**
- Version control for models
- Experiment tracking
- Model comparison
- Reproducibility
- Easy model deployment

### 4. API Endpoints Flow

```
Client Request
    │
    ▼
┌─────────────────┐
│  FastAPI Router │
└─────────────────┘
    │
    ├─► /api/v1/inventory
    │   └─► CRUD operations on inventory items
    │
    ├─► /api/v1/forecast/{item_id}
    │   └─► Load model → Generate forecast → Return
    │
    ├─► /api/v1/optimize
    │   └─► For each item: Forecast → Calculate optimal → Recommend
    │
    └─► /health
        └─► Check database, MLflow, system status
```

---

## 📊 Data Flow Diagram

```
┌─────────────┐
│   Sales     │
│  Transactions│
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Database   │
│  (SQLite)    │
└──────┬──────┘
       │
       ├─────────────────┐
       │                 │
       ▼                 ▼
┌─────────────┐   ┌─────────────┐
│  Training   │   │   API        │
│  Pipeline   │   │   Endpoints  │
└──────┬──────┘   └──────┬───────┘
       │                 │
       ▼                 │
┌─────────────┐         │
│  MLflow     │         │
│  Registry   │         │
└──────┬──────┘         │
       │                 │
       ▼                 ▼
┌─────────────┐   ┌─────────────┐
│  Deployed   │   │  Forecasts   │
│  Models     │   │  &           │
│             │   │  Optimization│
└─────────────┘   └─────────────┘
```

---

## 🎯 Use Cases & Examples

### Use Case 1: Daily Inventory Check

**Scenario:** Warehouse manager wants to check which items need reordering.

**Process:**
1. Call `GET /api/v1/inventory/low-stock`
2. System queries database for items where `current_stock <= min_stock`
3. Returns list of items needing attention
4. Manager reviews and places orders

### Use Case 2: Demand Forecasting

**Scenario:** Planning team needs 30-day demand forecast for Product X.

**Process:**
1. Call `GET /api/v1/forecast/5?horizon_days=30&model_type=xgboost`
2. System loads sales history for item 5
3. Loads trained XGBoost model from MLflow
4. Generates 30-day forecast with confidence intervals
5. Returns predictions for planning

### Use Case 3: Inventory Optimization

**Scenario:** CFO wants to optimize inventory levels across all products.

**Process:**
1. Call `POST /api/v1/optimize` with all item IDs
2. For each item:
   - Generate demand forecast
   - Calculate optimal stock level
   - Compare with current stock
   - Calculate cost impact
3. Returns recommendations with total cost impact
4. CFO reviews and approves reordering strategy

### Use Case 4: Model Retraining

**Scenario:** Monitoring detects model drift.

**Process:**
1. Monitoring script runs daily
2. Detects drift in Item 5's model (15% change in demand pattern)
3. Alerts system administrator
4. Administrator runs training:
   ```bash
   python src/training/train_models.py --item-id 5
   ```
5. New model trained and deployed
6. Future forecasts use updated model

---

## 🔧 Configuration & Customization

### Training Configuration (`config/training_config.yaml`)

```yaml
training:
  model_types: ["xgboost", "prophet", "linear_regression"]
  xgboost:
    n_estimators: 100      # Number of trees
    max_depth: 6           # Tree depth
    learning_rate: 0.1    # Learning rate
  data:
    train_split: 0.8      # 80% for training
    forecast_horizon_days: 30
```

**Customization:**
- Adjust model parameters for better performance
- Change train/test split ratios
- Modify forecast horizon
- Enable/disable hyperparameter tuning

### Environment Variables (`.env`)

```bash
DATABASE_URL=sqlite:///./inventory.db  # Database connection
MLFLOW_TRACKING_URI=http://localhost:5000  # MLflow server
FORECAST_HORIZON_DAYS=30  # Default forecast period
MIN_STOCK_THRESHOLD=10    # Low stock threshold
```

---

## 🚀 Getting Started Workflow

```
1. Install Dependencies
   └─ pip install -r requirements.txt

2. Set Up Environment
   └─ cp .env.example .env
   └─ Edit .env with your settings

3. Initialize Database
   └─ python scripts/init_db.py
   └─ Creates tables and sample data

4. Train Models
   └─ python src/training/train_models.py
   └─ Trains models for all items

5. Start API Server
   └─ uvicorn src.api.main:app --reload
   └─ API available at http://localhost:8000

6. Use the System
   └─ Access API docs at http://localhost:8000/docs
   └─ Make API calls for forecasts and optimization

7. Monitor Models
   └─ python monitoring/monitor_models.py
   └─ Check for drift and performance issues
```

---

## 📈 Performance Metrics Explained

**MAE (Mean Absolute Error):**
- Average difference between predicted and actual
- Lower is better
- Example: MAE=2.3 means average error of 2.3 units

**MSE (Mean Squared Error):**
- Average of squared differences
- Penalizes large errors more
- Lower is better

**RMSE (Root Mean Squared Error):**
- Square root of MSE
- In same units as target variable
- Lower is better

**MAPE (Mean Absolute Percentage Error):**
- Percentage error
- Easy to interpret
- Example: MAPE=12.5% means 12.5% average error

---

## 🎓 Key Concepts

### MLOps (Machine Learning Operations)
- Practices for deploying and maintaining ML models
- Includes versioning, monitoring, and automated retraining
- Ensures models stay accurate over time

### Demand Forecasting
- Predicting future product demand
- Uses historical sales data
- Accounts for seasonality and trends

### Inventory Optimization
- Finding optimal stock levels
- Balances cost vs. availability
- Prevents stockouts and overstocking

### Model Drift
- When model performance degrades over time
- Caused by changing data patterns
- Detected through monitoring
- Fixed by retraining

---

## 🔐 Security & Best Practices

1. **Database Security:**
   - Use environment variables for credentials
   - Use PostgreSQL in production (not SQLite)
   - Implement connection pooling

2. **API Security:**
   - Add authentication/authorization
   - Rate limiting
   - Input validation (already implemented with Pydantic)

3. **Model Security:**
   - Version control all models
   - Track model lineage
   - Monitor for adversarial inputs

4. **Data Privacy:**
   - Encrypt sensitive data
   - Implement access controls
   - Audit data access

---

## 📝 Summary

The Intelligent Inventory Management System is a complete MLOps solution that:

1. **Collects** sales data automatically
2. **Trains** ML models to predict demand
3. **Forecasts** future demand with confidence intervals
4. **Optimizes** inventory levels to minimize costs
5. **Monitors** model performance and detects drift
6. **Retrains** models when needed
7. **Provides** RESTful API for easy integration

The system is production-ready, scalable, and follows MLOps best practices for reliable, maintainable machine learning operations.

---

## 🎬 Video Script Outline

If creating a video, follow this structure:

1. **Introduction (2 min)**
   - What is the system?
   - Why MLOps for inventory?

2. **Architecture Overview (3 min)**
   - System components
   - Data flow

3. **Data Collection (2 min)**
   - How sales data is stored
   - Database structure

4. **Model Training (5 min)**
   - Training pipeline
   - Model types
   - MLflow integration

5. **Demand Forecasting (4 min)**
   - How forecasts are generated
   - Live demo

6. **Inventory Optimization (4 min)**
   - Optimization algorithm
   - Live demo

7. **Model Monitoring (3 min)**
   - Drift detection
   - Performance monitoring

8. **API Usage (3 min)**
   - Endpoints overview
   - Example requests

9. **Conclusion (2 min)**
   - Key takeaways
   - Next steps

**Total: ~28 minutes**

---

This document provides a complete understanding of how the system works. Use it as a reference guide or video script!

