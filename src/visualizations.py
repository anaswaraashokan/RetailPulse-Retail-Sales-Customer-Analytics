import os
import matplotlib.pyplot as plt
import pandas as pd

from src.db_connection import fetch_data

def get_monthly_revenue():

    query = """
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
    ORDER BY month
    """

    return fetch_data(query)


def get_category_revenue():

    query = """
    SELECT
        p.product_category_name,
        SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    JOIN products p
        ON oi.product_id = p.product_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.product_category_name
    ORDER BY revenue DESC
    LIMIT 10
    """

    return fetch_data(query)


def get_customer_spending():

    query = """
    SELECT
        c.customer_unique_id,
        SUM(oi.price) AS spending
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
    """

    return fetch_data(query)


def get_order_status():

    query = """
    SELECT
        order_status,
        COUNT(*) AS total_orders
    FROM orders
    GROUP BY order_status
    ORDER BY total_orders DESC
    """

    return fetch_data(query)


def get_regional_revenue():

    query = """
    SELECT
        c.customer_state,
        SUM(oi.price) AS revenue
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_state
    ORDER BY revenue DESC
    """

    return fetch_data(query)



from matplotlib.ticker import FuncFormatter

def monthly_revenue_chart(df):

    fig, ax = plt.subplots(figsize=(12, 5))

    # Dark chart background
    fig.patch.set_facecolor("#222B3A")
    ax.set_facecolor("#222B3A")

    # Draw line
    ax.plot(
        df["month"],
        df["revenue"],
        color="#38BDF8",
        marker="o",
        linewidth=2.5,
        markersize=6
    )

    # Titles and labels
    ax.set_title(
        "Monthly Revenue Trend",
        color="white",
        fontsize=16,
        fontweight="bold",
        pad=18
    )

    ax.set_xlabel("Month", color="white")
    ax.set_ylabel("Revenue (R$)", color="white")

    # Format Y-axis as currency
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"R$ {x/1_000_000:.1f}M")
    )

    # Axis colours
    ax.tick_params(colors="white")

    for spine in ax.spines.values():
        spine.set_color("#526174")

    # Grid
    ax.grid(
        True,
        linestyle="--",
        alpha=0.2,
        color="white"
    )

    plt.xticks(rotation=45)

    fig.tight_layout()

    return fig




def category_revenue_chart(df):

    fig, ax = plt.subplots(figsize=(10, 6))

    df = df.sort_values("revenue", ascending=True)

    ax.barh(
        df["product_category_name"],
        df["revenue"]
    )

    ax.set_title("Top 10 Product Categories by Revenue")
    ax.set_xlabel("Revenue (R$)")
    ax.set_ylabel("Product Category")

    fig.tight_layout()

    return fig


def customer_spending_chart(df):

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.hist(
        df["spending"],
        bins=30,
        edgecolor="black"
    )

    ax.set_title("Customer Spending Distribution")
    ax.set_xlabel("Customer Spending (R$)")
    ax.set_ylabel("Number of Customers")

    fig.tight_layout()

    return fig



def order_status_chart(df):

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create pie chart without crowded labels
    wedges, texts, autotexts = ax.pie(
        df["total_orders"],
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 3 else "",
        startangle=90,
        pctdistance=0.70,
        wedgeprops={
            "edgecolor": "white",
            "linewidth": 1.5
        }
    )

    # Create legend with status and order count
    total = df["total_orders"].sum()

    legend_labels = [
        f"{status}: {count:,} ({count / total * 100:.1f}%)"
        for status, count in zip(
            df["order_status"],
            df["total_orders"]
        )
    ]

    ax.legend(
        wedges,
        legend_labels,
        title="Order Status",
        loc="center left",
        bbox_to_anchor=(1, 0.5),
        fontsize=9
    )

    ax.set_title(
        "Order Status Distribution",
        fontsize=15,
        fontweight="bold",
        pad=20
    )

    ax.axis("equal")

    fig.tight_layout()

    return fig


def regional_revenue_chart(df):

    fig, ax = plt.subplots(figsize=(12, 6))

    df = df.sort_values("revenue", ascending=True)

    ax.barh(
        df["customer_state"],
        df["revenue"]
    )

    ax.set_title("Revenue by Brazilian State")
    ax.set_xlabel("Revenue (R$)")
    ax.set_ylabel("Customer State")

    fig.tight_layout()

    return fig


if __name__ == "__main__":

    os.makedirs("outputs", exist_ok=True)

    monthly_df = get_monthly_revenue()
    category_df = get_category_revenue()
    customer_df = get_customer_spending()
    status_df = get_order_status()
    regional_df = get_regional_revenue()

    charts = [
        ("monthly_revenue.png", monthly_revenue_chart(monthly_df)),
        ("category_revenue.png", category_revenue_chart(category_df)),
        ("customer_spending.png", customer_spending_chart(customer_df)),
        ("order_status.png", order_status_chart(status_df)),
        ("regional_revenue.png", regional_revenue_chart(regional_df))
    ]

    for filename, fig in charts:

        fig.savefig(
            f"outputs/{filename}",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

    print("All five charts generated successfully!")

