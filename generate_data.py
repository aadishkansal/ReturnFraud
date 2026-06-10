import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import sqlite3
import os

np.random.seed(42)
random.seed(42)

n_customers = 1000
n_orders = 10000

# --- Customers ---
customer_ids = [f"CUST{str(i).zfill(4)}" for i in range(1, n_customers+1)]
account_ages  = np.random.randint(1, 1500, n_customers)  # days since signup
cities = ['Mumbai','Delhi','Bengaluru','Hyderabad','Chennai',
          'Pune','Kolkata','Ahmedabad','Jaipur','Lucknow']
customer_city = np.random.choice(cities, n_customers)

# Flag ~8% customers as suspicious
suspicious_flag = np.random.choice([1,0], n_customers, p=[0.08, 0.92])

customers = pd.DataFrame({
    'customer_id':   customer_ids,
    'account_age_days': account_ages,
    'city':          customer_city,
    'is_suspicious': suspicious_flag
})

# --- Products ---
categories = {
    'Electronics':   (2000, 50000),
    'Fashion':       (300,  5000),
    'Home & Kitchen':(500,  8000),
    'Beauty':        (200,  3000),
    'Books':         (100,  1500),
    'Sports':        (500,  7000),
    'Toys':          (300,  4000),
    'Groceries':     (100,  1000),
}

products = []
for cat, (low, high) in categories.items():
    for i in range(25):
        products.append({
            'product_id':   f"{cat[:3].upper()}{str(i).zfill(3)}",
            'category':     cat,
            'product_name': f"{cat} Item {i+1}",
            'price':        round(random.uniform(low, high), 2)
        })

products_df = pd.DataFrame(products)

# --- Orders ---
start_date = datetime(2023, 1, 1)
order_rows = []

for i in range(n_orders):
    cust = customers.sample(1).iloc[0]
    prod = products_df.sample(1).iloc[0]
    order_date = start_date + timedelta(days=random.randint(0, 729))
    quantity = random.randint(1, 4)
    total = round(prod['price'] * quantity, 2)
    payment = random.choice(['UPI','Credit Card','Debit Card',
                              'Net Banking','COD','Wallet'])

    # Return logic
    base_return_prob = {
        'Electronics': 0.12, 'Fashion': 0.25,
        'Home & Kitchen': 0.10, 'Beauty': 0.08,
        'Books': 0.04, 'Sports': 0.09,
        'Toys': 0.10, 'Groceries': 0.03
    }[prod['category']]

    # Suspicious customers return more
    if cust['is_suspicious']:
        return_prob = min(base_return_prob * 4, 0.85)
    else:
        return_prob = base_return_prob

    is_returned = np.random.choice([1, 0],
                                    p=[return_prob, 1-return_prob])

    return_reason = None
    return_date   = None
    refund_amount = None
    days_to_return = None

    if is_returned:
        return_reasons = [
            'Defective product', 'Wrong item delivered',
            'Not as described', 'Changed mind',
            'Better price elsewhere', 'Damaged in transit',
            'Duplicate order', 'Gift not needed'
        ]
        # Suspicious customers use vague reasons more
        if cust['is_suspicious']:
            return_reason = random.choice(
                ['Changed mind','Not as described',
                 'Duplicate order','Gift not needed'])
        else:
            return_reason = random.choice(return_reasons)

        days_to_return = random.randint(1, 30)
        return_date    = order_date + timedelta(days=days_to_return)

        # Suspicious customers claim full refund more
        if cust['is_suspicious']:
            refund_amount = total
        else:
            refund_amount = round(total * random.uniform(0.7, 1.0), 2)

    order_rows.append({
        'order_id':       f"ORD{str(i+1).zfill(6)}",
        'customer_id':    cust['customer_id'],
        'product_id':     prod['product_id'],
        'category':       prod['category'],
        'product_name':   prod['product_name'],
        'order_date':     order_date.date(),
        'quantity':       quantity,
        'unit_price':     prod['price'],
        'total_amount':   total,
        'payment_method': payment,
        'city':           cust['city'],
        'is_returned':    is_returned,
        'return_reason':  return_reason,
        'return_date':    str(return_date.date()) if return_date else None,
        'days_to_return': days_to_return,
        'refund_amount':  refund_amount,
        'account_age_days': cust['account_age_days'],
        'is_suspicious':  cust['is_suspicious']
    })

orders_df = pd.DataFrame(order_rows)

# --- Save to CSV and SQLite ---
os.makedirs('data', exist_ok=True)
customers.to_csv('data/customers.csv', index=False)
products_df.to_csv('data/products.csv', index=False)
orders_df.to_csv('data/orders.csv', index=False)

conn = sqlite3.connect('data/fraud.db')
customers.to_sql('customers', conn, if_exists='replace', index=False)
products_df.to_sql('products', conn, if_exists='replace', index=False)
orders_df.to_sql('orders',    conn, if_exists='replace', index=False)
conn.close()

print(f"✓ Customers : {len(customers):,}")
print(f"✓ Products  : {len(products_df):,}")
print(f"✓ Orders    : {len(orders_df):,}")
print(f"✓ Returns   : {orders_df['is_returned'].sum():,}")
print(f"✓ fraud.db created")