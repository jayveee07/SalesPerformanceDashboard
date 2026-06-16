import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

"""
Sales Performance Dashboard — Synthetic Data Generator
Generates realistic retail sales data for Power BI demo.

Usage:
    python python/load_data.py

Output:
    data/raw_sales.csv
    data/dim_product.csv
    data/dim_customer.csv
    data/dim_store.csv
"""

np.random.seed(42)
random.seed(42)

# Config
NUM_PRODUCTS = 200
NUM_CUSTOMERS = 5000
NUM_STORES = 50
NUM_ORDERS = 50000
START_DATE = datetime(2020, 1, 1)
END_DATE = datetime(2026, 6, 1)

CATEGORIES = {
    "Electronics": ["Laptops", "Smartphones", "Tablets", "Accessories", "Headphones"],
    "Clothing": ["Men's", "Women's", "Kids'", "Shoes", "Accessories"],
    "Home & Garden": ["Furniture", "Decor", "Kitchen", "Gardening", "Tools"],
    "Sports": ["Fitness", "Outdoor", "Team Sports", "Swimming", "Cycling"],
    "Books": ["Fiction", "Non-Fiction", "Educational", "Comics", "Magazines"],
}

BRANDS = ["TechPro", "StyleCo", "HomeEase", "SportMax", "ReadWell",
          "Elite", "Prime", "ValuePlus", "Premium", "EcoFriendly"]

REGIONS = {
    "Northeast": ["NY", "MA", "PA", "NJ", "CT", "NH", "ME", "VT", "RI"],
    "Southeast": ["FL", "GA", "NC", "SC", "TN", "AL", "MS", "VA", "WV", "KY", "AR", "LA"],
    "Midwest": ["IL", "OH", "MI", "IN", "WI", "MN", "IA", "MO", "KS", "NE", "SD", "ND"],
    "Southwest": ["TX", "OK", "NM", "AZ", "NV", "CO", "UT"],
    "West": ["CA", "OR", "WA", "ID", "MT", "WY", "AK", "HI"],
}

FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
               "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan",
               "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen", "Christopher",
               "Lisa", "Daniel", "Nancy", "Matthew", "Betty", "Anthony", "Margaret",
               "Mark", "Sandra", "Donald", "Ashley", "Steven", "Kimberly", "Andrew"]

LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
              "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
              "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]


def generate_products():
    products = []
    for pid in range(1, NUM_PRODUCTS + 1):
        category = random.choice(list(CATEGORIES.keys()))
        subcategory = random.choice(CATEGORIES[category])
        brand = random.choice(BRANDS)
        base_price = {
            "Electronics": random.uniform(10, 2000),
            "Clothing": random.uniform(5, 300),
            "Home & Garden": random.uniform(5, 500),
            "Sports": random.uniform(10, 400),
            "Books": random.uniform(3, 80),
        }[category]
        cost_pct = random.uniform(0.4, 0.75)
        products.append({
            "ProductID": pid,
            "ProductName": f"{brand} {category} {subcategory} #{pid}",
            "Category": category,
            "SubCategory": subcategory,
            "Brand": brand,
            "UnitPrice": round(base_price, 2),
            "CostPrice": round(base_price * cost_pct, 2),
        })
    return pd.DataFrame(products)


def generate_customers():
    customers = []
    for cid in range(1, NUM_CUSTOMERS + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        state = random.choice([s for states in REGIONS.values() for s in states])
        segment = random.choices(
            ["Premium", "Standard", "Budget"],
            weights=[0.15, 0.55, 0.30]
        )[0]
        dob = START_DATE - timedelta(days=random.randint(6570, 25550))
        customers.append({
            "CustomerID": cid,
            "FirstName": first,
            "LastName": last,
            "Email": f"{first.lower()}.{last.lower()}{cid}@email.com",
            "Phone": f"555-{random.randint(100,999)}-{random.randint(1000,9999)}",
            "Gender": random.choice(["M", "F"]),
            "DateOfBirth": dob.strftime("%Y-%m-%d"),
            "City": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
                                   "Philadelphia", "San Antonio", "San Diego", "Dallas", "Austin"]),
            "State": state,
            "CustomerSegment": segment,
        })
    return pd.DataFrame(customers)


def generate_stores():
    stores = []
    for sid in range(1, NUM_STORES + 1):
        region = random.choice(list(REGIONS.keys()))
        state = random.choice(REGIONS[region])
        store_type = random.choices(["Retail", "Online", "Warehouse"], weights=[0.6, 0.3, 0.1])[0]
        stores.append({
            "StoreID": sid,
            "StoreName": f"Store #{sid} - {region} {store_type}",
            "StoreType": store_type,
            "City": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
            "State": state,
            "Region": region,
            "Country": "USA",
            "IsActive": random.choices([1, 0], weights=[0.95, 0.05])[0],
        })
    return pd.DataFrame(stores)


def generate_sales(products, customers, stores):
    sales = []
    returns = []
    order_id = 10000

    products["CostPrice"] = products["CostPrice"].fillna(products["UnitPrice"] * 0.6)

    for _ in range(NUM_ORDERS):
        order_id += 1
        num_lines = random.choices([1, 2, 3, 4, 5], weights=[0.4, 0.3, 0.15, 0.1, 0.05])[0]
        customer = customers.sample(1).iloc[0]
        store = stores.sample(1).iloc[0]
        order_date = START_DATE + timedelta(
            days=random.randint(0, (END_DATE - START_DATE).days),
            hours=random.randint(8, 20),
            minutes=random.randint(0, 59),
        )
        date_key = int(order_date.strftime("%Y%m%d"))

        for line in range(1, num_lines + 1):
            product = products.sample(1).iloc[0]
            qty = random.randint(1, 5)
            discount = random.choices([0, 0.05, 0.10, 0.15, 0.20, 0.25],
                                      weights=[0.6, 0.15, 0.1, 0.08, 0.05, 0.02])[0]
            unit_price = product["UnitPrice"]
            total = round(qty * unit_price * (1 - discount), 2)
            cost = round(qty * product["CostPrice"], 2)
            profit = round(total - cost, 2)

            sales.append({
                "OrderID": f"ORD-{order_id}",
                "OrderLineNum": line,
                "OrderDate": order_date.strftime("%Y-%m-%d"),
                "OrderDateKey": date_key,
                "CustomerID": int(customer["CustomerID"]),
                "ProductID": int(product["ProductID"]),
                "StoreID": int(store["StoreID"]),
                "Quantity": qty,
                "UnitPrice": unit_price,
                "Discount": discount,
                "TotalAmount": total,
                "CostAmount": cost,
                "ProfitAmount": profit,
                "PaymentMethod": random.choice(["Credit Card", "Debit Card", "PayPal", "Cash"]),
                "OrderStatus": "Completed",
            })

    return pd.DataFrame(sales)


def generate_date_dim():
    """Generate date dimension CSV (2018-01-01 to 2027-12-31)."""
    rows = []
    start = datetime(2018, 1, 1)
    end = datetime(2027, 12, 31)
    current = start
    while current <= end:
        rows.append({
            "DateKey": int(current.strftime("%Y%m%d")),
            "FullDate": current.strftime("%Y-%m-%d"),
            "Year": current.year,
            "Quarter": (current.month - 1) // 3 + 1,
            "QuarterName": f"Q{(current.month - 1) // 3 + 1}",
            "Month": current.month,
            "MonthName": current.strftime("%B"),
            "MonthShortName": current.strftime("%b"),
            "Day": current.day,
            "DayOfWeek": current.isoweekday(),
            "DayName": current.strftime("%A"),
            "IsWeekend": 1 if current.weekday() >= 5 else 0,
            "IsHoliday": 0,
        })
        current += timedelta(days=1)
    return pd.DataFrame(rows)


def generate_returns(sales_df):
    """Generate return data for ~5% of sales."""
    np.random.seed(42)
    n_returns = int(len(sales_df) * 0.05)
    return_indices = np.random.choice(len(sales_df), n_returns, replace=False)
    reasons = ["Defective", "Wrong item", "Changed mind", "Damaged", "Not as described"]
    returns = []
    for idx in return_indices:
        row = sales_df.iloc[idx]
        days_later = random.randint(1, 30)
        ret_date = datetime.strptime(row["OrderDate"], "%Y-%m-%d") + timedelta(days=days_later)
        returns.append({
            "SalesID": idx + 1,
            "ReturnDateKey": int(ret_date.strftime("%Y%m%d")),
            "ReturnReason": random.choice(reasons),
            "RefundAmount": round(row["TotalAmount"] * random.uniform(0.8, 1.0), 2),
            "ReturnQuantity": random.randint(1, row["Quantity"]),
            "ReturnStatus": random.choices(["Approved", "Pending", "Rejected"], weights=[0.7, 0.2, 0.1])[0],
        })
    return pd.DataFrame(returns)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    print("Generating date dimension...")
    date_dim = generate_date_dim()
    date_dim.to_csv("data/dim_date.csv", index=False)
    print(f"  -> {len(date_dim)} days (2018-2027)")

    print("Generating products...")
    products = generate_products()
    products.to_csv("data/dim_product.csv", index=False)
    print(f"  -> {len(products)} products")

    print("Generating customers...")
    customers = generate_customers()
    customers.to_csv("data/dim_customer.csv", index=False)
    print(f"  -> {len(customers)} customers")

    print("Generating stores...")
    stores = generate_stores()
    stores.to_csv("data/dim_store.csv", index=False)
    print(f"  -> {len(stores)} stores")

    print(f"Generating {NUM_ORDERS} orders of sales data...")
    sales_df = generate_sales(products, customers, stores)
    sales_df.to_csv("data/fact_sales.csv", index=False)
    print(f"  -> {len(sales_df)} line items")

    print("Generating returns data...")
    returns_df = generate_returns(sales_df)
    returns_df.to_csv("data/fact_returns.csv", index=False)
    print(f"  -> {len(returns_df)} return records")

    print("\nDone! Files saved to data/")
    print("  data/dim_date.csv")
    print("  data/dim_product.csv")
    print("  data/dim_customer.csv")
    print("  data/dim_store.csv")
    print("  data/fact_sales.csv")
    print("  data/fact_returns.csv")
