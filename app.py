
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from src.db_connection import fetch_data

from src.visualizations import (
    get_monthly_revenue,
    get_category_revenue,
    get_customer_spending,
    get_order_status,
    get_regional_revenue,
    monthly_revenue_chart,
    category_revenue_chart,
    customer_spending_chart,
    order_status_chart,
    regional_revenue_chart
)


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="RetailPulse Analytics",
    page_icon="📊",
    layout="wide"
)


# -----------------------------
# CUSTOM CSS
# -----------------------------

st.markdown("""
<style>

.stApp {
    background-color: #151923;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #F3F4F6;
}

div[data-testid="stMetric"] {
    background-color: #222B3A;
    border: 1px solid #343F50;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #AAB5C5;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

section[data-testid="stSidebar"] {
    background-color: #1D2430;
}

hr {
    border-color: #343F50;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------
# DASHBOARD HEADER
# -----------------------------

st.title("📊 RetailPulse Analytics")

st.caption(
    "Retail Sales and Customer Insights Platform"
)


# -----------------------------
# FETCH KPI DATA
# -----------------------------

revenue_query = """
SELECT ROUND(SUM(oi.price), 2) AS revenue
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
"""

orders_query = """
SELECT COUNT(*) AS total_orders
FROM orders
"""

customers_query = """
SELECT COUNT(DISTINCT customer_unique_id) AS total_customers
FROM customers
"""

aov_query = """
SELECT
    ROUND(
        SUM(order_revenue) / COUNT(*), 2
    ) AS average_order_value
FROM (
    SELECT
        oi.order_id,
        SUM(oi.price) AS order_revenue
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.order_id
) AS order_totals
"""


revenue = fetch_data(revenue_query).iloc[0, 0]
total_orders = fetch_data(orders_query).iloc[0, 0]
total_customers = fetch_data(customers_query).iloc[0, 0]
aov = fetch_data(aov_query).iloc[0, 0]


# -----------------------------
# DISPLAY IMPROVED KPI CARDS
# -----------------------------

st.subheader("Business Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:

    with st.container(border=True):

        st.metric(
            "Total Revenue",
            f"R$ {revenue:,.2f}" if revenue is not None else "R$ 0.00"
        )


with col2:

    with st.container(border=True):

        st.metric(
            "Total Orders",
            f"{total_orders:,}"
        )


with col3:

    with st.container(border=True):

        st.metric(
            "Unique Customers",
            f"{total_customers:,}"
        )


with col4:

    with st.container(border=True):

        st.metric(
            "Average Order Value",
            f"R$ {aov:,.2f}" if aov is not None else "R$ 0.00"
        )


st.divider()


# -----------------------------
# DASHBOARD NAVIGATION
# -----------------------------

section = st.sidebar.radio(
    "Dashboard Navigation",
    [
        "Business Overview",
        "Sales Analysis",
        "Customer Insights",
        "Product Analysis",
        "Order Analysis"
    ]
)


# -----------------------------
# BUSINESS OVERVIEW
# -----------------------------

if section == "Business Overview":

    st.header("Business Overview")

    monthly_df = get_monthly_revenue()
    category_df = get_category_revenue()
    status_df = get_order_status()

    st.subheader("Monthly Revenue Trend")

    fig = monthly_revenue_chart(monthly_df)

    st.pyplot(fig)

    plt.close(fig)

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top Product Categories")

        fig = category_revenue_chart(category_df)

        st.pyplot(fig)

        plt.close(fig)

    with col2:

        st.subheader("Order Status Distribution")

        fig = order_status_chart(status_df)

        st.pyplot(fig)

        plt.close(fig)



# -----------------------------
# BUSINESS OVERVIEW
# -----------------------------

if section == "Business Overview":

    st.header("Business Overview")

    monthly_df = get_monthly_revenue()
    category_df = get_category_revenue()
    status_df = get_order_status()

    st.subheader("Monthly Revenue Trend")

    fig = monthly_revenue_chart(monthly_df)
    st.pyplot(fig)
    plt.close(fig)

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top Product Categories")

        fig = category_revenue_chart(category_df)
        st.pyplot(fig)
        plt.close(fig)

    with col2:

        st.subheader("Order Status Distribution")

        fig = order_status_chart(status_df)
        st.pyplot(fig)
        plt.close(fig)

    # -----------------------------
    # BUSINESS INSIGHTS
    # -----------------------------

    st.divider()

    st.header("Business Insights")

    regional_df = get_regional_revenue()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top Product Category")

        if not category_df.empty:

            top_category = category_df.iloc[0]

            st.metric(
                "Highest Revenue Category",
                str(top_category["product_category_name"])
            )

            st.write(
                f"Revenue: R$ {top_category['revenue']:,.2f}"
            )

    with col2:

        st.subheader("Top Performing State")

        if not regional_df.empty:

            top_state = regional_df.iloc[0]

            st.metric(
                "Highest Revenue State",
                str(top_state["customer_state"])
            )

            st.write(
                f"Revenue: R$ {top_state['revenue']:,.2f}"
            )





# -----------------------------
# SALES ANALYSIS
# -----------------------------

elif section == "Sales Analysis":

    st.header("Sales Analysis")

    st.subheader("Filter Sales Data")

    date_query = """
    SELECT
        MIN(DATE(order_purchase_timestamp)) AS min_date,
        MAX(DATE(order_purchase_timestamp)) AS max_date
    FROM orders
    """

    date_limits = fetch_data(date_query).iloc[0]

    start_date, end_date = st.date_input(
        "Select Date Range",
        value=(
            pd.to_datetime(date_limits["min_date"]).date(),
            pd.to_datetime(date_limits["max_date"]).date()
        )
    )

    monthly_query = """
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp >= %(start_date)s
      AND o.order_purchase_timestamp < DATE_ADD(
          %(end_date)s, INTERVAL 1 DAY
      )
    GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
    ORDER BY month
    """

    monthly_df = fetch_data(
        monthly_query,
        params={
            "start_date": start_date,
            "end_date": end_date
        }
    )

    st.subheader("Monthly Revenue Trend")

    fig = monthly_revenue_chart(monthly_df)

    st.pyplot(fig)

    plt.close(fig)
# -----------------------------
# CUSTOMER INSIGHTS
# -----------------------------

elif section == "Customer Insights":

    st.header("Customer Insights")

    customer_df = get_customer_spending()

    st.subheader("Customer Spending Distribution")

    fig = customer_spending_chart(customer_df)

    st.pyplot(fig)

    plt.close(fig)

    st.subheader("Customer Spending Data")

    st.dataframe(customer_df.head(20), use_container_width=True)


# -----------------------------
# PRODUCT ANALYSIS
# -----------------------------

elif section == "Product Analysis":

    st.header("Product Analysis")

    category_df = get_category_revenue()

    st.subheader("Top 10 Product Categories")

    fig = category_revenue_chart(category_df)

    st.pyplot(fig)

    plt.close(fig)

    st.dataframe(category_df, use_container_width=True)


# -----------------------------
# ORDER ANALYSIS
# -----------------------------

elif section == "Order Analysis":

    st.header("Order Analysis")

    status_df = get_order_status()

    st.subheader("Order Status Distribution")

    fig = order_status_chart(status_df)

    st.pyplot(fig)

    plt.close(fig)

    st.dataframe(status_df, use_container_width=True)
