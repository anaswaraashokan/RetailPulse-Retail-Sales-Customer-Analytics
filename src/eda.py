
import pandas as pd

from src.db_connection import fetch_data

query = """
SELECT
    oi.price,
    oi.freight_value,
    p.product_category_name,
    c.customer_state
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
JOIN customers c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
"""

df = fetch_data(query)

# Numerical summary
print(df.describe())

# Price distribution summary
print(df["price"].describe())

# Top product categories by item count
print(df["product_category_name"].value_counts().head(10))

# Revenue by state
print(
    df.groupby("customer_state")["price"]
    .sum()
    .sort_values(ascending=False)
)
