import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_blinkit_data(num_records=1000):
    """
    Generate synthetic Blinkit delivery data for analysis
    """
    np.random.seed(42)
    
    # Product categories
    categories = ['Groceries', 'Electronics', 'Personal Care', 'Snacks & Beverages', 
                 'Home & Kitchen', 'Fruits & Vegetables', 'Medicines', 'Baby Care']
    
    # Delivery zones
    zones = ['North Delhi', 'South Delhi', 'East Delhi', 'West Delhi', 'Central Delhi',
             'Gurgaon', 'Noida', 'Faridabad', 'Ghaziabad']
    
    # Payment methods
    payment_methods = ['Credit Card', 'Debit Card', 'UPI', 'Cash on Delivery', 'Wallet']
    
    # Customer ratings
    ratings = [1, 2, 3, 4, 5]
    
    # Generate dates for the last 3 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    data = []
    
    for i in range(num_records):
        order_date = start_date + timedelta(
            days=random.randint(0, 90),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        # Peak hours have higher order values
        hour = order_date.hour
        if 12 <= hour <= 14 or 19 <= hour <= 21:  # Lunch and dinner time
            order_value = np.random.normal(1200, 300)
        else:
            order_value = np.random.normal(800, 200)
        
        order_value = max(200, min(3000, order_value))  # Cap between 200 and 3000
        
        delivery_time = np.random.normal(25, 10)  # Average delivery time 25 minutes
        delivery_time = max(10, min(60, delivery_time))  # Cap between 10-60 minutes
        
        # Weekend and peak hours have slightly longer delivery times
        if order_date.weekday() >= 5 or (12 <= hour <= 14 or 19 <= hour <= 21):
            delivery_time += np.random.normal(5, 2)
        
        record = {
            'order_id': f'BLK{10000 + i}',
            'order_date': order_date,
            'order_value': round(order_value, 2),
            'delivery_time': round(delivery_time, 1),
            'category': random.choice(categories),
            'zone': random.choice(zones),
            'payment_method': random.choice(payment_methods),
            'customer_rating': random.choice(ratings),
            'items_count': random.randint(1, 15),
            'delivery_fee': random.choice([0, 19, 29, 39]),
            'is_peak_hours': 1 if (12 <= hour <= 14 or 19 <= hour <= 21) else 0,
            'is_weekend': 1 if order_date.weekday() >= 5 else 0
        }
        
        data.append(record)
    
    df = pd.DataFrame(data)
    return df

def save_sample_data():
    """Generate and save sample data to CSV"""
    df = generate_blinkit_data(5000)
    df.to_csv('blinkit_data.csv', index=False)
    print("Sample data generated and saved as 'blinkit_data.csv'")
    print(f"Dataset shape: {df.shape}")
    print("\nFirst few records:")
    print(df.head())
    
    return df

if __name__ == "__main__":
    df = save_sample_data()