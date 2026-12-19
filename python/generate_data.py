
from pathlib import Path
import random

import numpy as np
import pandas as pd
from faker import Faker


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

NUM_CUSTOMERS = 1500
NUM_PRODUCTS = 50
NUM_ORDERS = 5000

START_DATE = pd.Timestamp("2025-01-01")
END_DATE = pd.Timestamp("2025-12-31")


# =====================================================
# 2. BUSINESS REFERENCE DATA
# =====================================================

countries = [
    "United States",
    "United Kingdom",
    "Canada",
    "Australia",
    "Germany",
    "France",
    "India",
    "Singapore"
]

categories = [
    "Electronics",
    "Clothing",
    "Home & Kitchen",
    "Beauty",
    "Sports"
]

payment_methods = [
    "Credit Card",
    "Debit Card",
    "PayPal",
    "Bank Transfer"
]

order_statuses = [
    "completed",
    "cancelled",
    "refunded"
]


# =====================================================
# 3. GENERATE CUSTOMERS
# =====================================================

customers = []

for customer_num in range(1, NUM_CUSTOMERS + 1):

    customers.append({
        "customer_id": f"CUST{customer_num:05d}",
        "customer_name": fake.name(),
        "email": fake.email(),
        "country": random.choice(countries),
        "signup_date": fake.date_between_dates(
            date_start=pd.Timestamp("2022-01-01").date(),
            date_end=pd.Timestamp("2024-12-31").date()
        )
    })

customers_df = pd.DataFrame(customers)


# =====================================================
# 4. GENERATE PRODUCTS
# =====================================================

product_catalog = {
    "Electronics": [
        "Wireless Headphones",
        "Smart Watch",
        "Bluetooth Speaker",
        "Phone Case",
        "Keyboard"
    ],

    "Clothing": [
        "Cotton T-Shirt",
        "Running Jacket",
        "Casual Shirt",
        "Jeans"
    ],

    "Home & Kitchen": [
        "Coffee Maker",
        "Travel Mug",
        "Desk Lamp",
        "Office Chair",
        "Laptop Stand"
    ],

    "Beauty": [
        "Face Serum",
        "Moisturizer",
        "Sunscreen",
        "Face Cleanser"
    ],

    "Sports": [
        "Running Shoes",
        "Water Bottle",
        "Yoga Mat",
        "Backpack"
    ]
}

products = []

for product_num in range(1, NUM_PRODUCTS + 1):

    category = random.choice(categories)

    product_name = random.choice(
        product_catalog[category]
    )

    price = round(random.uniform(10, 500), 2)
    cost = round(price * random.uniform(0.35, 0.70), 2)

    products.append({
        "product_id": f"PROD{product_num:04d}",
        "product_name": product_name + f" Model {product_num}",
        "category": category,
        "unit_cost": cost,
        "list_price": price,
        "description": fake.sentence()
    })

products_df = pd.DataFrame(products)


# =====================================================
# 5. GENERATE ORDERS
# =====================================================

orders = []

customer_ids = customers_df["customer_id"].tolist()

for order_num in range(1, NUM_ORDERS + 1):

    order_date = START_DATE + pd.Timedelta(
        days=random.randint(0, (END_DATE - START_DATE).days),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59)
    )

    orders.append({
        "order_id": f"ORD{order_num:06d}",
        "customer_id": random.choice(customer_ids),
        "order_date": order_date,
        "status": random.choices(
            order_statuses,
            weights=[0.88, 0.07, 0.05]
        )[0],
        "payment_method": random.choice(payment_methods)
    })

orders_df = pd.DataFrame(orders)


# =====================================================
# 6. GENERATE ORDER ITEMS
# =====================================================

order_items = []

item_num = 1

for order in orders:

    number_of_items = random.randint(1, 4)

    selected_products = products_df.sample(
        n=number_of_items,
        replace=False,
        random_state=None
    )

    for _, product in selected_products.iterrows():

        order_items.append({
            "order_item_id": f"ITEM{item_num:07d}",
            "order_id": order["order_id"],
            "product_id": product["product_id"],
            "quantity": random.randint(1, 5),
            "unit_price": product["list_price"],
            "discount_pct": random.choice(
                [0, 0, 0, 5, 10, 15, 20]
            )
        })

        item_num += 1

order_items_df = pd.DataFrame(order_items)


# =====================================================
# 7. INTRODUCE CONTROLLED DATA QUALITY ISSUES
# =====================================================

# Duplicate records
customers_df = pd.concat([
    customers_df,
    customers_df.sample(15, random_state=10)
], ignore_index=True)

products_df = pd.concat([
    products_df,
    products_df.sample(3, random_state=11)
], ignore_index=True)

# Introduce two deliberate conflicting product records
conflicting_products = []

for product_id in ["PROD0038", "PROD0046"]:

    original_record = products_df.loc[
        products_df["product_id"] == product_id
    ].iloc[0].copy()

    alternative_category = next(
        category
        for category in categories
        if category != original_record["category"]
    )

    conflicting_record = original_record.copy()
    conflicting_record["category"] = alternative_category

    conflicting_products.append(conflicting_record)

products_df = pd.concat(
    [products_df, pd.DataFrame(conflicting_products)],
    ignore_index=True
)


# Missing values

customers_df.loc[
    customers_df.sample(40, random_state=14).index,
    "email"
] = np.nan

products_df.loc[
    products_df.sample(5, random_state=15).index,
    "description"
] = np.nan

orders_df.loc[
    orders_df.sample(25, random_state=16).index,
    "payment_method"
] = np.nan

order_items_df.loc[
    order_items_df.sample(30, random_state=17).index,
    "unit_price"
] = np.nan

order_items_df.loc[
    order_items_df.sample(35, random_state=18).index,
    "discount_pct"
] = np.nan


# Invalid quantities

invalid_quantity_rows = order_items_df.sample(
    20,
    random_state=19
).index

order_items_df.loc[
    invalid_quantity_rows[:10],
    "quantity"
] = 0

order_items_df.loc[
    invalid_quantity_rows[10:],
    "quantity"
] = -2


# Inconsistent category formatting

orders_df.loc[
    orders_df.sample(30, random_state=20).index,
    "payment_method"
] = " " + "credit card" + " "

category_format_rows = products_df.sample(
    15,
    random_state=21
).index

products_df.loc[
    category_format_rows,
    "category"
] = products_df.loc[
    category_format_rows,
    "category"
].apply(lambda x: f" {x.lower()} ")


# =====================================================
# 8. SAVE RAW DATASETS
# =====================================================

datasets = {
    "customers": customers_df,
    "products": products_df,
    "orders": orders_df,
    "order_items": order_items_df
}

for name, df in datasets.items():

    file_path = RAW_DIR / f"{name}.csv"

    df.to_csv(file_path, index=False)

    print(
        f"{name}.csv saved | "
        f"Rows: {len(df):,} | "
        f"Columns: {len(df.columns)}"
    )


# =====================================================
# 9. GENERATION SUMMARY
# =====================================================

print("\n" + "=" * 55)
print("E-COMMERCE DATA GENERATION COMPLETED")
print("=" * 55)

print(f"Customers: {len(customers_df):,}")
print(f"Products: {len(products_df):,}")
print(f"Orders: {len(orders_df):,}")
print(f"Order Items: {len(order_items_df):,}")

print(f"\nRaw data location: {RAW_DIR}")
