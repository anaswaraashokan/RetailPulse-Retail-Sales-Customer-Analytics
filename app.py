import streamlit as st
import pandas as pd

from src.db_connection import fetch_data
from src.visualizations import (
    get_monthly_revenue, get_daily_revenue, get_category_revenue,
    get_customer_spending, get_order_status, get_regional_revenue,
    get_retention_cohorts, get_top_products, get_delivery_performance,
    revenue_trend_chart, category_chart, order_status_chart,
    regional_chart, customer_spending_chart, retention_heatmap,
    delivery_chart
)

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="RetailPulse | Analytics Workspace",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# PREMIUM WHITE THEME + MODERN SIDEBAR
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
 --canvas:#F5F7FC; --surface:#FFFFFF; --surface2:#F8F9FE;
 --ink:#171B2E; --muted:#737B91; --line:#E6E9F2;
 --purple:#7047E8; --blue:#2589E8; --green:#159B70;
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#F8F9FD 0%,#F2F4FA 100%);color:var(--ink);}
.block-container {max-width:1680px;padding:1.15rem 1.65rem 2.5rem;}
h1 {color:#171B2E!important;font-size:2rem!important;font-weight:800!important;letter-spacing:-.8px;}
h2,h3 {color:#20243A!important;}
[data-testid="stCaptionContainer"] p {color:#858CA0;font-size:.78rem;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#FFFFFF 0%,#F8F9FE 100%);border-right:1px solid #E6E9F2;}
[data-testid="stSidebar"] > div:first-child {background:transparent;}
[data-testid="stSidebar"] .block-container {padding:1.25rem .85rem 1.5rem;}
[data-testid="stSidebar"] div[role="radiogroup"] {gap:5px;}
[data-testid="stSidebar"] div[role="radiogroup"] label {background:transparent;border:1px solid transparent;border-radius:12px;padding:10px 12px;margin:1px 0;min-height:43px;transition:all .16s ease;}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background:#F1EDFF;border-color:#E5DCFF;}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {background:linear-gradient(105deg,#7047E8,#5730C8);border-color:#7047E8;box-shadow:0 7px 18px rgba(112,71,232,.20);}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) * {color:#fff!important;font-weight:700;}
[data-testid="stSidebar"] div[role="radiogroup"] label p {font-size:.86rem;font-weight:600;color:#454B60;}
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {display:none;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#FFFFFF,#FBFAFF)!important;border:1px solid #E8EAF2;border-radius:16px;padding:15px 17px;box-shadow:0 5px 18px rgba(36,43,76,.055);}
[data-testid="stMetricLabel"] p {color:#737B91!important;font-size:.77rem;font-weight:600;}
[data-testid="stMetricValue"] {color:#171B2E!important;font-size:1.55rem;font-weight:800;}
[data-testid="stMetricDelta"] {font-size:.75rem;}
[data-testid="stVerticalBlockBorderWrapper"] {background:linear-gradient(145deg,rgba(255,255,255,.99),rgba(252,252,255,.99));border:1px solid #E5E8F0;border-radius:17px;padding:13px 15px;box-shadow:0 5px 18px rgba(36,43,76,.045);}
div[data-testid="stDataFrame"] {border:1px solid #E5E8F0;border-radius:12px;}
[data-testid="stDataFrame"] * {color:#252A3D;}
.stButton button {border:1px solid #7047E8;border-radius:10px;color:white;font-weight:700;background:linear-gradient(110deg,#7047E8,#8B65F2);}
.stButton button:hover {color:white;border:1px solid #9A7AFF;background:#6038D8;}
.stDownloadButton button {border-radius:9px;border:1px solid #D9D0FA;color:#5730C8;background:#F5F1FF;}
[data-testid="stSelectbox"] > div,[data-testid="stSegmentedControl"] {border-radius:10px;}
[data-baseweb="select"] > div {background:#FFFFFF!important;border-color:#DDE1EC!important;color:#252A3D!important;}
[data-baseweb="popover"],[data-baseweb="menu"] {background:#FFFFFF!important;color:#252A3D!important;}
[data-testid="stCheckbox"] label,[data-testid="stToggle"] label {color:#454B60!important;}
hr {border-color:#E6E9F2;}
[data-testid="stAlert"] {background:#F5F2FF;border:1px solid #E3DAFF;color:#37304F;}
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================
def scalar(query, default=0):
    result = fetch_data(query)
    if result.empty or pd.isna(result.iloc[0, 0]):
        return default
    return result.iloc[0, 0]


def money(value):
    try:
        return f"R$ {float(value):,.0f}"
    except (TypeError, ValueError):
        return "R$ 0"


def section_heading(title, subtitle=None):
    st.markdown(
        f"<div style='font-size:1.02rem;font-weight:800;color:#171B2E'>{title}</div>",
        unsafe_allow_html=True
    )
    if subtitle:
        st.caption(subtitle)


def render_chart(fig):
    chart_config = {
        "displayModeBar": True,
        "displaylogo": False,
        "modeBarButtonsToRemove": ["lasso2d", "select2d"]
    }
    st.plotly_chart(fig, use_container_width=True, config=chart_config)


def render_table(df, height=300):
    if df is None or df.empty:
        st.info("No records are available for this selection.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True, height=height)

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("""
    <div style="padding:5px 8px 20px 8px">
        <div style="display:flex;align-items:center;gap:9px">
            <div style="width:37px;height:37px;border-radius:12px;
                        background:linear-gradient(135deg,#6847E8,#9A7BFF);
                        color:white;display:flex;align-items:center;
                        justify-content:center;font-size:21px;font-weight:800">
                R
            </div>
            <div>
                <div style="font-size:21px;font-weight:800;color:#171B2E;
                            letter-spacing:-.8px;line-height:1.1">RetailPulse</div>
                <div style="font-size:9px;color:#858CA0;font-weight:700;
                            letter-spacing:1.7px;margin-top:4px">
                    COMMERCE INTELLIGENCE
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:10px;font-weight:800;color:#858CA0;
                letter-spacing:1.4px;padding:2px 10px 8px">
        WORKSPACE
    </div>
    """, unsafe_allow_html=True)

    pages = {
        "◫   Overview": "Overview",
        "▥   Sales performance": "Sales Performance",
        "♙   Customer intelligence": "Customer Intelligence",
        "◇   Product analytics": "Product Analytics",
        "▤   Orders & delivery": "Order & Delivery"
    }
    selected_label = st.radio(
        "Main navigation",
        list(pages.keys()),
        label_visibility="collapsed",
        key="retailpulse_navigation"
    )
    page = pages[selected_label]

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:1px;background:#ECECF3;margin:8px 4px 16px'></div>",
                unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:10px;font-weight:800;color:#858CA0;
                letter-spacing:1.4px;padding:0 10px 8px">
        DASHBOARD CONTROLS
    </div>
    """, unsafe_allow_html=True)

    revenue_view = st.segmented_control(
        "Revenue interval",
        options=["Daily", "Monthly"],
        default="Daily",
        key="revenue_interval",
        help="Change the time interval used in the overview revenue chart."
    )
    cohort_limit = st.selectbox(
        "Retention cohorts",
        options=[6, 8, 12],
        index=1,
        help="Choose how many recent monthly cohorts appear in the heatmap."
    )
    ranking_limit = st.selectbox(
        "Top categories / products",
        options=[5, 10, 15],
        index=1
    )
    show_tables = st.toggle("Show detailed data tables", value=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    if st.button("↻  Refresh dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("<div style='height:1px;background:#ECECF3;margin:18px 4px 13px'></div>",
                unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#F5F1FF;border:1px solid #E5DCFF;
                border-radius:13px;padding:12px 12px">
        <div style="font-size:11px;font-weight:800;color:#7047E8">
            ✦ YOUR ANALYTICS WORKSPACE
        </div>
        <div style="font-size:11px;color:#646C82;line-height:1.55;margin-top:5px">
            Explore sales, customers, products and delivery performance
            in one place.
        </div>
    </div>
    <div style="padding:17px 7px 3px;color:#858CA0;font-size:9px;
                font-weight:700;letter-spacing:1px">
        POWERED BY PYTHON · MYSQL · STREAMLIT
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PAGE HEADER
# ============================================================
left_header, right_header = st.columns([4, 1])
with left_header:
    st.markdown(
        "<div style='color:#7047E8;font-size:.72rem;font-weight:800;"
        "letter-spacing:1.7px'>RETAILPULSE ANALYTICS</div>",
        unsafe_allow_html=True
    )
    st.title(page)
    st.caption("Explore business performance and discover actionable insights from your data.")
with right_header:
    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
    st.markdown(
        "<div style='text-align:right;color:#858A9B;font-size:11px;"
        "font-weight:600'>OLIST BRAZILIAN E-COMMERCE</div>",
        unsafe_allow_html=True
    )

# ============================================================
# KPI CARDS
# ============================================================
try:
    total_revenue = scalar("""
        SELECT COALESCE(SUM(oi.price),0)
        FROM order_items oi
        JOIN orders o ON o.order_id=oi.order_id
        WHERE o.order_status='delivered'
    """)
    total_orders = scalar("SELECT COUNT(*) FROM orders")
    unique_customers = scalar(
        "SELECT COUNT(DISTINCT customer_unique_id) FROM customers"
    )
    average_order_value = scalar("""
        SELECT COALESCE(AVG(order_total),0)
        FROM (
            SELECT oi.order_id, SUM(oi.price) AS order_total
            FROM order_items oi
            JOIN orders o ON o.order_id=oi.order_id
            WHERE o.order_status='delivered'
            GROUP BY oi.order_id
        ) AS order_totals
    """)
    delivered_orders = scalar(
        "SELECT COUNT(*) FROM orders WHERE order_status='delivered'"
    )
    delivered_rate = (
        float(delivered_orders) / float(total_orders) * 100
        if total_orders else 0
    )
except Exception as error:
    st.error("Database connection failed. Check MySQL, your database name and .env credentials.")
    st.exception(error)
    st.stop()

kpi_cols = st.columns(5)
kpi_cols[0].metric("Total revenue", money(total_revenue),
                   help="Delivered orders; item price excludes freight.")
kpi_cols[1].metric("Total orders", f"{int(total_orders):,}")
kpi_cols[2].metric("Unique customers", f"{int(unique_customers):,}")
kpi_cols[3].metric("Average order value", money(average_order_value))
kpi_cols[4].metric("Delivered order rate", f"{delivered_rate:.1f}%")

st.markdown("<div style='height:7px'></div>", unsafe_allow_html=True)


# ============================================================
# OVERVIEW PAGE
# ============================================================
if page == "Overview":
    try:
        daily_revenue = get_daily_revenue()
        monthly_revenue = get_monthly_revenue()
        revenue_data = daily_revenue if revenue_view == "Daily" else monthly_revenue

        cohorts = get_retention_cohorts(cohort_limit)
        categories = get_category_revenue(ranking_limit)
        statuses = get_order_status()
        regions = get_regional_revenue()
        products = get_top_products(ranking_limit)
        delivery = get_delivery_performance()

        # Row 1: Main revenue chart + status distribution
        col1, col2 = st.columns([1.45, 1], gap="medium")
        with col1:
            with st.container(border=True):
                section_heading(
                    "Revenue performance",
                    f"{revenue_view} revenue from delivered orders"
                )
                render_chart(revenue_trend_chart(
                    revenue_data, monthly=(revenue_view == "Monthly")
                ))
                if not revenue_data.empty:
                    st.download_button(
                        "↓ Export revenue CSV",
                        revenue_data.to_csv(index=False).encode("utf-8"),
                        file_name=f"retailpulse_{revenue_view.lower()}_revenue.csv",
                        mime="text/csv"
                    )
        with col2:
            with st.container(border=True):
                section_heading("Order status mix", "Distribution across all order statuses")
                render_chart(order_status_chart(statuses))

        # Row 2: Retention + category
        col3, col4 = st.columns([1.1, 1], gap="medium")
        with col3:
            with st.container(border=True):
                section_heading(
                    "Customer retention cohorts",
                    f"Monthly repeat-purchase rate · latest {cohort_limit} cohorts"
                )
                if cohorts.empty:
                    st.info("Retention data is not available.")
                else:
                    render_chart(retention_heatmap(cohorts))
        with col4:
            with st.container(border=True):
                section_heading("Category performance", f"Top {ranking_limit} categories by revenue")
                render_chart(category_chart(categories))

        # Row 3: Products + region
        col5, col6 = st.columns([1.1, 1], gap="medium")
        with col5:
            with st.container(border=True):
                section_heading("Top products", "Ranked by delivered item revenue")
                if show_tables:
                    render_table(products, 285)
                else:
                    render_chart(category_chart(categories))
                if not products.empty:
                    st.download_button(
                        "↓ Export product CSV",
                        products.to_csv(index=False).encode("utf-8"),
                        file_name="retailpulse_top_products.csv",
                        mime="text/csv"
                    )
        with col6:
            with st.container(border=True):
                section_heading("Regional revenue", "Top 10 Brazilian states")
                render_chart(regional_chart(regions.head(10)))


        # Row 4: Delivery + concise insight cards
        col7, col8 = st.columns([1.1, 1], gap="medium")
        with col7:
            with st.container(border=True):
                section_heading("Delivery performance", "Average delivery days by purchase month")
                if delivery.empty:
                    st.info("Delivery timestamp data is not available.")
                else:
                    render_chart(delivery_chart(delivery))
        with col8:
            with st.container(border=True):
                section_heading("Business highlights", "Quick observations from your dataset")
                if not monthly_revenue.empty:
                    monthly_copy = monthly_revenue.copy()
                    monthly_copy["revenue"] = pd.to_numeric(
                        monthly_copy["revenue"], errors="coerce"
                    )
                    best_month = monthly_copy.loc[monthly_copy["revenue"].idxmax()]
                    st.markdown(
                        f"**Best revenue month**  \n{best_month['month']} · "
                        f"{money(best_month['revenue'])}"
                    )
                    if len(monthly_copy) > 1:
                        current = float(monthly_copy.iloc[-1]["revenue"])
                        previous = float(monthly_copy.iloc[-2]["revenue"])
                        change = ((current - previous) / previous * 100) if previous else 0
                        st.markdown(f"**Latest month change**  \n{change:+.1f}%")
                if not categories.empty:
                    st.markdown(f"**Leading category**  \n{categories.iloc[0]['category']}")
                if not regions.empty:
                    st.markdown(f"**Top customer state**  \n{regions.iloc[0]['state']}")
                st.caption("Revenue uses item prices for delivered orders and excludes freight.")

    except Exception as error:
        st.error("The Overview page could not be loaded. Check the database tables and column names.")
        st.exception(error)


# ============================================================
# SALES PERFORMANCE PAGE
# ============================================================
elif page == "Sales Performance":
    monthly = get_monthly_revenue()
    categories = get_category_revenue(15)
    regions = get_regional_revenue()

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        with st.container(border=True):
            section_heading("Monthly revenue trend", "Delivered orders")
            render_chart(revenue_trend_chart(monthly, monthly=True))
    with col2:
        with st.container(border=True):
            section_heading("Revenue by category")
            render_chart(category_chart(categories))

    with st.container(border=True):
        section_heading("Revenue by customer state")
        render_chart(regional_chart(regions))

    if show_tables:
        with st.container(border=True):
            section_heading("Monthly revenue data")
            render_table(monthly, 280)


# ============================================================
# CUSTOMER INTELLIGENCE PAGE
# ============================================================
elif page == "Customer Intelligence":
    customers = get_customer_spending()
    cohorts = get_retention_cohorts(12)

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        with st.container(border=True):
            section_heading("Customer spending distribution")
            render_chart(customer_spending_chart(customers))
    with col2:
        with st.container(border=True):
            section_heading("Customer retention cohorts")
            if cohorts.empty:
                st.info("Not enough order history to calculate retention.")
            else:
                render_chart(retention_heatmap(cohorts))

    if show_tables:
        with st.container(border=True):
            section_heading("Highest-spending customers", "Customer identifiers are anonymized")
            render_table(customers.head(50), 420)


# ============================================================
# PRODUCT ANALYTICS PAGE
# ============================================================
elif page == "Product Analytics":
    categories = get_category_revenue(20)
    products = get_top_products(30)

    col1, col2 = st.columns([1.1, 1], gap="medium")
    with col1:
        with st.container(border=True):
            section_heading("Category revenue ranking")
            render_chart(category_chart(categories))
    with col2:
        with st.container(border=True):
            section_heading("Top products by revenue")
            if show_tables:
                render_table(products, 430)
            else:
                st.info("Enable detailed data tables in the sidebar to view product records.")


# ============================================================
# ORDER & DELIVERY PAGE
# ============================================================
elif page == "Order & Delivery":
    statuses = get_order_status()
    delivery = get_delivery_performance()

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        with st.container(border=True):
            section_heading("Order status distribution")
            render_chart(order_status_chart(statuses))
    with col2:
        with st.container(border=True):
            section_heading("Delivery duration by month")
            if delivery.empty:
                st.info("Delivery timestamp data is not available.")
            else:
                render_chart(delivery_chart(delivery))

    if show_tables:
        with st.container(border=True):
            section_heading("Order status details")
            render_table(statuses, 300)


# ============================================================
# FOOTER
# ============================================================
st.markdown("""
<div style="text-align:center;padding:25px 0 5px;color:#858CA0;
            font-size:10px;font-weight:700;letter-spacing:1.1px">
    RETAILPULSE · COMMERCE INTELLIGENCE · PYTHON + MYSQL + STREAMLIT
</div>
""", unsafe_allow_html=True)
