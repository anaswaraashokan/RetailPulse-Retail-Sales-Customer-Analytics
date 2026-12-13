
import streamlit as st
import pandas as pd
from datetime import date

from src.db_connection import fetch_data
from src.visualizations import (
    get_monthly_revenue, get_daily_revenue, get_category_revenue,
    get_customer_spending, get_order_status, get_regional_revenue,
    get_retention_cohorts, get_top_products, get_delivery_performance,
    revenue_trend_chart, category_chart, order_status_chart,
    regional_chart, customer_spending_chart, retention_heatmap,
    delivery_chart
)

st.set_page_config(
    page_title="RetailPulse | Commerce Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------- DESIGN SYSTEM -------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
 --canvas:#F6F7FB; --surface:#FFFFFF; --ink:#171B2E; --muted:#747B91;
 --line:#E8EAF2; --purple:#6C4CF1; --purple2:#8B6CFF; --green:#159B72;
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:var(--canvas); color:var(--ink);}
.block-container {max-width:1540px; padding-top:1.6rem; padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#FFFFFF; border-right:1px solid var(--line);}
[data-testid="stSidebar"] .block-container {padding-top:1.8rem;}
[data-testid="stMetric"] {
 background:#fff; border:1px solid var(--line); border-radius:18px;
 padding:18px 20px; box-shadow:0 5px 18px rgba(28,34,66,.045);
}
[data-testid="stMetricLabel"] p {color:var(--muted)!important;font-size:.82rem;font-weight:600;}
[data-testid="stMetricValue"] {color:var(--ink)!important;font-size:1.65rem;font-weight:800;}
[data-testid="stMetricDelta"] {font-size:.76rem;font-weight:600;}
[data-testid="stVerticalBlockBorderWrapper"] {
 background:#fff; border:1px solid var(--line); border-radius:18px;
 padding:14px 16px; box-shadow:0 5px 18px rgba(28,34,66,.035);
}
h1 {font-size:2rem!important;letter-spacing:-.7px;font-weight:800!important;color:var(--ink)!important;}
h2,h3 {color:var(--ink)!important;letter-spacing:-.25px;}
p, label {color:var(--ink);}
[data-testid="stCaptionContainer"] p {color:var(--muted);}
.stButton button {
 border:0; border-radius:10px; color:white; font-weight:700;
 background:linear-gradient(110deg,#6746E8,#9674FF);
}
.stButton button:hover {color:white;border:0;background:#5638D4;}
div[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:12px;}
hr {border-color:var(--line);}
div[data-testid="stAlert"] {border-radius:12px;}
/* Sidebar radio navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
 padding:8px 10px; border-radius:10px;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background:#F2EFFF;}
</style>
""", unsafe_allow_html=True)

# ------------------------- HELPERS -------------------------
def scalar(query, default=0):
    df = fetch_data(query)
    if df.empty or pd.isna(df.iloc[0, 0]):
        return default
    return df.iloc[0, 0]

def money(v):
    try:
        return f"R$ {float(v):,.0f}"
    except (TypeError, ValueError):
        return "R$ 0"

def panel_title(title, subtitle=None):
    st.markdown(f"<div style='font-size:1.02rem;font-weight:800;color:#171B2E'>{title}</div>", unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)

def safe_table(df, height=300):
    if df is None or df.empty:
        st.info("There is no data available for this section yet.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True, height=height)

# ------------------------- SIDEBAR -------------------------
with st.sidebar:
    st.markdown("""
    <div style="padding:2px 4px 18px 4px">
      <div style="font-size:25px;font-weight:800;color:#6746E8;letter-spacing:-1px">◈ RetailPulse</div>
      <div style="font-size:10px;color:#8B90A2;font-weight:700;letter-spacing:2px;margin-top:3px">COMMERCE INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("**WORKSPACE**")
    page = st.radio(
        "Navigation",
        ["Overview", "Sales Performance", "Customer Intelligence",
         "Product Analytics", "Order & Delivery"],
        label_visibility="collapsed"
    )
    st.divider()
    st.markdown("**DATA SOURCE**")
    st.caption("Olist Brazilian E-Commerce")
    st.caption("MySQL · Python · Streamlit")
    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
    st.caption("RETAILPULSE  ·  PORTFOLIO PROJECT")

# ------------------------- HEADER / FILTER -------------------------
top1, top2 = st.columns([4, 1.25])
with top1:
    st.markdown("<div style='color:#6C4CF1;font-size:.75rem;font-weight:800;letter-spacing:1.6px'>COMMERCE OVERVIEW</div>", unsafe_allow_html=True)
    st.title(page)
    st.caption("Understand sales performance, customer behaviour and operational trends.")
with top2:
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    if st.button("↻  Refresh dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# ------------------------- KPI QUERIES -------------------------
try:
    revenue = scalar("""
        SELECT COALESCE(SUM(oi.price),0)
        FROM order_items oi JOIN orders o ON o.order_id=oi.order_id
        WHERE o.order_status='delivered'
    """)
    order_count = scalar("SELECT COUNT(*) FROM orders")
    customer_count = scalar("SELECT COUNT(DISTINCT customer_unique_id) FROM customers")
    aov = scalar("""
        SELECT COALESCE(AVG(order_total),0) FROM (
          SELECT oi.order_id, SUM(oi.price) AS order_total
          FROM order_items oi JOIN orders o ON o.order_id=oi.order_id
          WHERE o.order_status='delivered' GROUP BY oi.order_id
        ) t
    """)
    delivered = scalar("SELECT COUNT(*) FROM orders WHERE order_status='delivered'")
    delivery_rate = (float(delivered) / float(order_count) * 100) if order_count else 0
except Exception as e:
    st.error("Unable to connect to the RetailPulse database. Check your .env settings and MySQL service.")
    st.exception(e)
    st.stop()

k = st.columns(5)
k[0].metric("Total revenue", money(revenue), help="Delivered orders; item price excludes freight.")
k[1].metric("Total orders", f"{int(order_count):,}")
k[2].metric("Unique customers", f"{int(customer_count):,}")
k[3].metric("Average order value", money(aov))
k[4].metric("Delivered order rate", f"{delivery_rate:.1f}%")

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

# ------------------------- OVERVIEW -------------------------
if page == "Overview":
    try:
        daily = get_daily_revenue()
        monthly = get_monthly_revenue()
        cohorts = get_retention_cohorts()
        categories = get_category_revenue()
        statuses = get_order_status()
        regions = get_regional_revenue()
        products = get_top_products()
        delivery = get_delivery_performance()

        left, right = st.columns([1.55, 1], gap="large")
        with left:
            with st.container(border=True):
                panel_title("Revenue performance", "Daily revenue from delivered orders · latest available 30-day period")
                st.plotly_chart(revenue_trend_chart(daily), use_container_width=True, config={"displayModeBar": False})
        with right:
            with st.container(border=True):
                panel_title("Customer retention", "Monthly cohort repeat-purchase rate")
                if cohorts.empty:
                    st.info("Retention data is not available.")
                else:
                    st.plotly_chart(retention_heatmap(cohorts), use_container_width=True, config={"displayModeBar": False})

        insight_col, stat_col = st.columns([1.55, 1], gap="large")
        with insight_col:
            with st.container(border=True):
                st.markdown("""
                <div style="background:linear-gradient(110deg,#F2EDFF,#F8F5FF);border:1px solid #E3D9FF;border-radius:13px;padding:15px 17px">
                  <div style="font-size:12px;color:#6846E8;font-weight:800;letter-spacing:1px">✦ RETAILPULSE BUSINESS INSIGHT</div>
                  <div style="font-size:15px;color:#282044;font-weight:700;margin-top:7px">Turn transaction data into better decisions.</div>
                  <div style="font-size:12px;color:#6F6983;margin-top:4px">Explore revenue trends, identify valuable product categories and understand repeat-customer behaviour.</div>
                </div>
                """, unsafe_allow_html=True)
                if not monthly.empty and len(monthly) >= 2:
                    latest = float(monthly.iloc[-1]["revenue"])
                    prior = float(monthly.iloc[-2]["revenue"])
                    if prior:
                        pct = (latest-prior)/prior*100
                        word = "higher" if pct >= 0 else "lower"
                        st.write(f"Latest available month revenue is **{abs(pct):.1f}% {word}** than the previous month.")
                    else:
                        st.write("There is no comparable revenue in the previous month.")
                else:
                    st.write("More monthly history is needed for a month-over-month comparison.")
        with stat_col:
            with st.container(border=True):
                panel_title("Order status mix", "Distribution across all order statuses")
                st.plotly_chart(order_status_chart(statuses), use_container_width=True, config={"displayModeBar": False})

        pleft, pright = st.columns([1.25, 1], gap="large")
        with pleft:
            with st.container(border=True):
                panel_title("Top products by revenue", "Product-level performance for delivered orders")
                safe_table(products, 300)
        with pright:
            with st.container(border=True):
                panel_title("Top product categories", "Revenue contribution by category")
                st.plotly_chart(category_chart(categories), use_container_width=True, config={"displayModeBar": False})

        bottom1, bottom2 = st.columns(2, gap="large")
        with bottom1:
            with st.container(border=True):
                panel_title("Regional performance", "Revenue by customer state")
                st.plotly_chart(regional_chart(regions.head(10)), use_container_width=True, config={"displayModeBar": False})
        with bottom2:
            with st.container(border=True):
                panel_title("Delivery performance", "Average delivery duration by month")
                if delivery.empty:
                    st.info("Delivery timestamps are not available.")
                else:
                    st.plotly_chart(delivery_chart(delivery), use_container_width=True, config={"displayModeBar": False})
    except Exception as e:
        st.error("The overview could not be loaded. Check that all seven source tables and timestamp columns are available.")
        st.exception(e)

# ------------------------- SALES -------------------------
elif page == "Sales Performance":
    sales, categories = get_monthly_revenue(), get_category_revenue()
    a, b = st.columns([1.4, 1], gap="large")
    with a:
        with st.container(border=True):
            panel_title("Monthly revenue trend", "Delivered orders · item value excluding freight")
            st.plotly_chart(revenue_trend_chart(sales, monthly=True), use_container_width=True)
    with b:
        with st.container(border=True):
            panel_title("Revenue by category")
            st.plotly_chart(category_chart(categories), use_container_width=True)
    regions = get_regional_revenue()
    with st.container(border=True):
        panel_title("Revenue by customer state")
        st.plotly_chart(regional_chart(regions), use_container_width=True)
    safe_table(sales, 260)

# ------------------------- CUSTOMER INTELLIGENCE -------------------------
elif page == "Customer Intelligence":
    customers, cohorts = get_customer_spending(), get_retention_cohorts()
    a, b = st.columns(2, gap="large")
    with a:
        with st.container(border=True):
            panel_title("Customer spending distribution")
            st.plotly_chart(customer_spending_chart(customers), use_container_width=True)
    with b:
        with st.container(border=True):
            panel_title("Retention cohort heatmap")
            if cohorts.empty:
                st.info("Not enough order history to calculate retention.")
            else:
                st.plotly_chart(retention_heatmap(cohorts), use_container_width=True)
    with st.container(border=True):
        panel_title("Highest-spending customers", "Customer IDs are anonymized in the Olist dataset")
        safe_table(customers.head(50), 420)

# ------------------------- PRODUCT ANALYTICS -------------------------
elif page == "Product Analytics":
    categories, products = get_category_revenue(), get_top_products(limit=30)
    a, b = st.columns([1.15, 1], gap="large")
    with a:
        with st.container(border=True):
            panel_title("Category revenue ranking")
            st.plotly_chart(category_chart(categories), use_container_width=True)
    with b:
        with st.container(border=True):
            panel_title("Top products")
            safe_table(products, 420)

# ------------------------- ORDERS & DELIVERY -------------------------
elif page == "Order & Delivery":
    statuses, delivery = get_order_status(), get_delivery_performance()
    a, b = st.columns(2, gap="large")
    with a:
        with st.container(border=True):
            panel_title("Order status distribution")
            st.plotly_chart(order_status_chart(statuses), use_container_width=True)
    with b:
        with st.container(border=True):
            panel_title("Delivery duration by month")
            if delivery.empty:
                st.info("Delivery timestamp data is not available.")
            else:
                st.plotly_chart(delivery_chart(delivery), use_container_width=True)
    with st.container(border=True):
        panel_title("Order status details")
        safe_table(statuses, 300)

st.markdown("""
<div style="text-align:center;padding:28px 0 5px;color:#9AA0B2;font-size:11px">
 RETAILPULSE · E-COMMERCE ANALYTICS PLATFORM · BUILT WITH PYTHON, MYSQL & STREAMLIT
</div>
""", unsafe_allow_html=True)
