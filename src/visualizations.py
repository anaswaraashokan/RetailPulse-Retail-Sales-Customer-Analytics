import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.db_connection import fetch_data

PURPLE = "#7547F5"
PALETTE = ["#7547F5", "#269BFF", "#20D6A0", "#F4A340", "#F04F8A", "#9B7BFF", "#31C7C8"]
LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, Arial, sans-serif", color="#51596F", size=11),
    margin=dict(l=12, r=12, t=35, b=12),
    hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#D9DDED", font_color="#20243A"),
)

def polish(fig, height=320):
    fig.update_layout(**LAYOUT, height=height, showlegend=False)
    fig.update_xaxes(showgrid=False, linecolor="#DDE2ED", zeroline=False, tickfont=dict(color="#626B80"))
    fig.update_yaxes(showgrid=True, gridcolor="#E9ECF3", zeroline=False, linecolor="#DDE2ED", tickfont=dict(color="#626B80"))
    return fig

# ---------------------- SQL DATA RETRIEVAL ----------------------
def get_monthly_revenue():
    return fetch_data("""
      SELECT DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m') AS month,
             SUM(oi.price) AS revenue
      FROM orders o JOIN order_items oi ON o.order_id=oi.order_id
      WHERE o.order_status='delivered'
        AND o.order_purchase_timestamp IS NOT NULL
      GROUP BY DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m')
      ORDER BY month
    """)

def get_daily_revenue():
    return fetch_data("""
      SELECT DATE(o.order_purchase_timestamp) AS day,
             ROUND(SUM(oi.price),2) AS revenue
      FROM orders o
      JOIN order_items oi ON o.order_id=oi.order_id
      WHERE o.order_status='delivered'
        AND o.order_purchase_timestamp IS NOT NULL
        AND o.order_purchase_timestamp >= (
          SELECT DATE_SUB(MAX(order_purchase_timestamp), INTERVAL 29 DAY)
          FROM orders
          WHERE order_status='delivered'
            AND order_purchase_timestamp IS NOT NULL
        )
      GROUP BY DATE(o.order_purchase_timestamp)
      ORDER BY day
    """)

def get_category_revenue(limit=10):
    return fetch_data(f"""
      SELECT COALESCE(p.product_category_name,'Unknown') AS category,
             SUM(oi.price) AS revenue
      FROM order_items oi
      JOIN orders o ON o.order_id=oi.order_id
      JOIN products p ON p.product_id=oi.product_id
      WHERE o.order_status='delivered'
      GROUP BY COALESCE(p.product_category_name,'Unknown')
      ORDER BY revenue DESC
      LIMIT {int(limit)}
    """)

def get_customer_spending():
    return fetch_data("""
      SELECT c.customer_unique_id AS customer_id,
             COUNT(DISTINCT o.order_id) AS orders,
             ROUND(SUM(oi.price),2) AS total_spending
      FROM customers c
      JOIN orders o ON o.customer_id=c.customer_id
      JOIN order_items oi ON oi.order_id=o.order_id
      WHERE o.order_status='delivered'
      GROUP BY c.customer_unique_id
      ORDER BY total_spending DESC
    """)

def get_order_status():
    return fetch_data("""
      SELECT order_status, COUNT(*) AS total_orders
      FROM orders GROUP BY order_status
      ORDER BY total_orders DESC
    """)

def get_regional_revenue():
    return fetch_data("""
      SELECT c.customer_state AS state, SUM(oi.price) AS revenue
      FROM customers c
      JOIN orders o ON o.customer_id=c.customer_id
      JOIN order_items oi ON oi.order_id=o.order_id
      WHERE o.order_status='delivered'
      GROUP BY c.customer_state ORDER BY revenue DESC
    """)

def get_top_products(limit=10):
    # Aggregate each product independently to avoid multiplying rows through joins.
    return fetch_data(f"""
      SELECT oi.product_id AS product_id,
             COALESCE(p.product_category_name,'Unknown') AS category,
             COUNT(DISTINCT oi.order_id) AS orders,
             COUNT(*) AS item_units,
             ROUND(SUM(oi.price),2) AS revenue
      FROM order_items oi
      JOIN orders o ON o.order_id=oi.order_id
      LEFT JOIN products p ON p.product_id=oi.product_id
      WHERE o.order_status='delivered'
      GROUP BY oi.product_id, p.product_category_name
      ORDER BY revenue DESC
      LIMIT {int(limit)}
    """)

def get_retention_cohorts(limit=8):
    raw = fetch_data("""
      SELECT c.customer_unique_id AS customer_id,
             DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m-01') AS order_month
      FROM customers c JOIN orders o ON o.customer_id=c.customer_id
      WHERE o.order_purchase_timestamp IS NOT NULL
        AND o.order_status NOT IN ('canceled','unavailable')
      GROUP BY c.customer_unique_id, DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m-01')
    """)
    if raw.empty:
        return pd.DataFrame()
    raw["order_month"] = pd.to_datetime(raw["order_month"])
    first = raw.groupby("customer_id")["order_month"].min().rename("cohort_month")
    raw = raw.join(first, on="customer_id")
    raw["period"] = (
      (raw["order_month"].dt.year-raw["cohort_month"].dt.year)*12
      + raw["order_month"].dt.month-raw["cohort_month"].dt.month
    )
    size = raw.groupby("cohort_month")["customer_id"].nunique()
    rates = raw.groupby(["cohort_month","period"])["customer_id"].nunique().div(size, level="cohort_month")*100
    matrix = rates.unstack().reindex(columns=range(6))
    matrix = matrix.tail(int(limit))
    matrix.index = matrix.index.strftime("%b %Y")
    matrix.index.name = "Cohort"
    matrix.columns = [f"M{i}" for i in range(6)]
    return matrix

def get_delivery_performance():
    return fetch_data("""
      SELECT DATE_FORMAT(order_purchase_timestamp,'%Y-%m') AS month,
             ROUND(AVG(DATEDIFF(order_delivered_customer_date,
                                order_purchase_timestamp)),1) AS avg_delivery_days
      FROM orders
      WHERE order_status='delivered'
        AND order_purchase_timestamp IS NOT NULL
        AND order_delivered_customer_date IS NOT NULL
      GROUP BY DATE_FORMAT(order_purchase_timestamp,'%Y-%m')
      ORDER BY month
    """)

# ---------------------- PLOTLY CHARTS ----------------------
def revenue_trend_chart(df, monthly=False):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No revenue data available", x=.5, y=.5, showarrow=False)
        fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
        return polish(fig, 300)
    xcol = "month" if monthly else "day"
    data = df.copy()
    data[xcol] = pd.to_datetime(data[xcol])
    data["revenue"] = pd.to_numeric(data["revenue"], errors="coerce").fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Bar(
      x=data[xcol], y=data["revenue"], name="Revenue",
      marker=dict(color=data["revenue"], colorscale=[[0,"#269BFF"],[0.48,"#7547F5"],[1,"#B58CFF"]], line=dict(width=0)),
      hovertemplate="%{x|%d %b %Y}<br><b>R$ %{y:,.2f}</b><extra></extra>"
    ))
    fig.update_layout(**LAYOUT, height=330, bargap=.28, xaxis_title=None)
    fig.update_xaxes(showgrid=False, tickformat="%d %b" if not monthly else "%b %Y")
    fig.update_yaxes(title="Revenue (R$)", gridcolor="#E9ECF3", tickprefix="R$ ")
    return fig

def category_chart(df):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No category data available", x=.5, y=.5, showarrow=False)
        return polish(fig, 300)
    d = df.sort_values("revenue", ascending=True).copy()
    fig = px.bar(d, x="revenue", y="category", orientation="h",
                 color="revenue", color_continuous_scale=["#269BFF", "#7547F5"])
    fig.update_layout(**LAYOUT, height=max(280, len(d)*34), coloraxis_showscale=False)
    fig.update_traces(hovertemplate="%{y}<br><b>R$ %{x:,.2f}</b><extra></extra>")
    fig.update_xaxes(title="Revenue (R$)", tickprefix="R$ ", gridcolor="#E9ECF3")
    fig.update_yaxes(title="", showgrid=False)
    return fig

def order_status_chart(df):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No order status data available", x=.5, y=.5, showarrow=False)
        return polish(fig, 300)
    fig = go.Figure(go.Pie(
      labels=df["order_status"].str.replace("_"," ").str.title(),
      values=df["total_orders"], hole=.68,
      marker=dict(colors=PALETTE, line=dict(color="#FFFFFF", width=3)),
      textinfo="percent", hovertemplate="%{label}<br>%{value:,} orders (%{percent})<extra></extra>"
    ))
    total = int(df["total_orders"].sum())
    fig.add_annotation(text=f"<b>{total:,}</b><br><span style='font-size:11px'>Orders</span>",
                        x=.5,y=.5,showarrow=False,font=dict(size=20,color="#20243A"))
    fig.update_layout(**LAYOUT, height=320, legend=dict(orientation="h",y=-.12,x=.5,xanchor="center",font=dict(size=9)))
    return fig

def regional_chart(df):
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No regional data available", x=.5, y=.5, showarrow=False)
        return polish(fig, 300)
    d = df.sort_values("revenue", ascending=True)
    fig = px.bar(d, x="revenue", y="state", orientation="h", color_discrete_sequence=["#7547F5"])
    fig.update_layout(**LAYOUT, height=max(280,len(d)*28))
    fig.update_traces(hovertemplate="%{y}<br><b>R$ %{x:,.2f}</b><extra></extra>")
    fig.update_xaxes(title="Revenue (R$)", tickprefix="R$ ", gridcolor="#E9ECF3")
    fig.update_yaxes(title="",showgrid=False)
    return fig

def customer_spending_chart(df):
    fig = px.histogram(df, x="total_spending", nbins=35, color_discrete_sequence=["#7547F5"]) if not df.empty else go.Figure()
    fig.update_layout(**LAYOUT,height=320,bargap=.08)
    fig.update_traces(hovertemplate="Spending: R$ %{x:,.2f}<br>Customers: %{y}<extra></extra>")
    fig.update_xaxes(title="Customer spending (R$)",tickprefix="R$ ",gridcolor="#E9ECF3")
    fig.update_yaxes(title="Customers",gridcolor="#E9ECF3")
    return fig

def retention_heatmap(matrix):
    if matrix.empty:
        fig = go.Figure()
        fig.add_annotation(text="No cohort data available",x=.5,y=.5,showarrow=False)
        return polish(fig,280)
    z = matrix.values.astype(float)
    text = [[f"{v:.0f}%" if pd.notna(v) else "—" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(
      z=z,x=list(matrix.columns),y=list(matrix.index),text=text,texttemplate="%{text}",
      colorscale=[[0,"#F0ECFF"],[.5,"#B8A5FF"],[1,"#7047E8"]],
      zmin=0,zmax=100,showscale=False,
      hovertemplate="Cohort: %{y}<br>Period: %{x}<br>Retention: %{text}<extra></extra>"
    ))
    fig.update_layout(**{**LAYOUT, "margin": dict(l=10,r=8,t=15,b=10)}, height=330)
    fig.update_xaxes(side="top",title="",showgrid=False)
    fig.update_yaxes(title="",autorange="reversed",showgrid=False)
    return fig

def delivery_chart(df):
    fig = px.line(df,x="month",y="avg_delivery_days",markers=True,
                  color_discrete_sequence=["#7547F5"]) if not df.empty else go.Figure()
    fig.update_layout(**LAYOUT,height=300)
    fig.update_traces(line=dict(width=3),marker=dict(size=7),
                      hovertemplate="%{x}<br><b>%{y:.1f} days</b><extra></extra>")
    fig.update_xaxes(title="",showgrid=False)
    fig.update_yaxes(title="Average days",gridcolor="#E9ECF3")
    return fig
