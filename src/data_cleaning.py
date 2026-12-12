
import pandas as pd

from src.db_connection import fetch_data

query = """
SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,

    c.customer_unique_id,
    c.customer_city,
    c.customer_state,

    p.product_category_name,

    oi.product_id,
    oi.price,
    oi.freight_value

FROM orders o

JOIN customers c
    ON o.customer_id = c.customer_id

JOIN order_items oi
    ON o.order_id = oi.order_id

JOIN products p
    ON oi.product_id = p.product_id
"""

df = fetch_data(query)

print(df.head())
print(df.shape)
print(df.info())


print(df.isnull().sum())

print(df.duplicated().sum())

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"],
    errors="coerce"
)

df["product_category_name"] = (
    df["product_category_name"].fillna("Unknown")
)

df["year"] = df["order_purchase_timestamp"].dt.year

df["month"] = (
    df["order_purchase_timestamp"].dt.to_period("M")
    .astype(str)
)

print(df[df["price"] < 0])


import os

# Create data folder if it doesn't exist
os.makedirs("data", exist_ok=True)

# Save cleaned dataset
df.to_csv(
    "data/retailpulse_cleaned.csv",
    index=False
)

print("Cleaned dataset saved successfully!")

df.to_csv(
    "data/retailpulse_cleaned.csv",
    index=False
)