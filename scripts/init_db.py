"""Initialize database with sample data."""
import sys
import os
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.database import engine, Base, SessionLocal
from src.utils.models import InventoryItem, SalesRecord

def create_sample_data():
    """Create sample inventory and sales data."""
    db = SessionLocal()
    
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # Sample categories
        categories = ["Electronics", "Clothing", "Food", "Books", "Toys", "Home & Garden"]
        suppliers = ["Supplier A", "Supplier B", "Supplier C", "Supplier D"]
        locations = ["Warehouse 1", "Warehouse 2", "Warehouse 3"]
        
        # Create sample inventory items
        items = []
        for i in range(20):
            item = InventoryItem(
                name=f"Product {i+1}",
                sku=f"SKU-{i+1:04d}",
                category=random.choice(categories),
                current_stock=random.randint(50, 500),
                min_stock=random.randint(10, 50),
                max_stock=random.randint(500, 1000),
                unit_price=round(random.uniform(10.0, 500.0), 2),
                supplier=random.choice(suppliers),
                location=random.choice(locations)
            )
            items.append(item)
            db.add(item)
        
        db.commit()
        
        # Create sample sales records
        start_date = datetime.now() - timedelta(days=180)
        
        for item in items:
            # Generate sales records for the past 180 days
            for day in range(180):
                sale_date = start_date + timedelta(days=day)
                
                # Simulate sales with some seasonality
                base_quantity = random.randint(1, 20)
                # Weekend boost
                if sale_date.weekday() >= 5:
                    base_quantity = int(base_quantity * 1.5)
                # Random variation
                quantity = max(1, int(base_quantity * random.uniform(0.5, 1.5)))
                
                # Create sales record
                sales_record = SalesRecord(
                    item_id=item.id,
                    quantity=quantity,
                    sale_date=sale_date,
                    price=item.unit_price * random.uniform(0.9, 1.0)  # Slight discount variation
                )
                db.add(sales_record)
        
        db.commit()
        print(f"Created {len(items)} inventory items and sales records for the past 180 days")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating sample data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Initializing database...")
    create_sample_data()
    print("Database initialized successfully!")

