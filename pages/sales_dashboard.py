import streamlit as st
import pandas as pd
import plotly.express as px
from chatbot.chat_ui import render_chatbot
from sqlalchemy import text
from database import engine
from styles import apply_styles, dashboard_header

st.set_page_config(
    page_title="Sales & Customer Intelligence",
    page_icon="📊",
    layout="wide"
)
apply_styles()

dashboard_header(
    "Sales & Customer Intelligence",
    "Monitor sales, profitability and customer behaviour"
)

purple = "#8B2FC9"

@st.cache_data(ttl=600)
def run_query(query, params=None):

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection,
            params=params
        )

date_query = """
SELECT
    MIN(DATE(order_date_time)) AS min_date,
    MAX(DATE(order_date_time)) AS max_date
FROM sales
"""

dates = run_query(date_query)

min_date = dates["min_date"].iloc[0]
max_date = dates["max_date"].iloc[0]

cities = run_query("""
    SELECT DISTINCT city
    FROM stores
    ORDER BY city
""")["city"].dropna().tolist()

categories = run_query("""
    SELECT DISTINCT category
    FROM products
    ORDER BY category
""")["category"].dropna().tolist()

segments = run_query("""
    SELECT DISTINCT customer_segment
    FROM customers
    ORDER BY customer_segment
""")["customer_segment"].dropna().tolist()

st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

city = st.sidebar.selectbox(
    "Select Store City",
    ["All"] + cities
)

category = st.sidebar.selectbox(
    "Select Category",
    ["All"] + categories
)

segment = st.sidebar.selectbox(
    "Select Customer Segment",
    ["All"] + segments
)

if len(date_range) != 2:
    st.warning("Please select a complete date range.")
    st.stop()

start_date, end_date = date_range

conditions = [
    "s.order_status = 'Delivered'",
    "s.order_date_time >= :start_date",
    """s.order_date_time <
       DATE_ADD(:end_date, INTERVAL 1 DAY)"""
]

params = {
    "start_date": start_date,
    "end_date": end_date
}

if city != "All":
    conditions.append("st.city = :city")
    params["city"] = city

if category != "All":
    conditions.append("p.category = :category")
    params["category"] = category

if segment != "All":
    conditions.append("c.customer_segment = :segment")
    params["segment"] = segment

where_clause = " AND ".join(conditions)

kpi_query = f"""
SELECT
    COALESCE(SUM(s.net_amount), 0) AS revenue,

    COALESCE(SUM(s.order_profit), 0) AS profit,

    COUNT(*) AS delivered_orders,

    COUNT(DISTINCT s.customer_id) AS customers,

    COALESCE(AVG(s.net_amount), 0) AS aov,

    COALESCE(
        SUM(s.order_profit) /
        NULLIF(SUM(s.net_amount), 0) * 100,
        0
    ) AS profit_margin

FROM sales s

JOIN products p
    ON s.product_id = p.product_id

JOIN customers c
    ON s.customer_id = c.customer_id

JOIN stores st
    ON s.store_id = st.store_id

WHERE {where_clause}
"""

kpi = run_query(kpi_query, params).iloc[0]

repeat_query = f"""
WITH customer_orders AS (

    SELECT
        s.customer_id,
        COUNT(*) AS total_orders

    FROM sales s

    JOIN products p
        ON s.product_id = p.product_id

    JOIN customers c
        ON s.customer_id = c.customer_id

    JOIN stores st
        ON s.store_id = st.store_id

    WHERE {where_clause}

    GROUP BY s.customer_id
)

SELECT
    COALESCE(
        SUM(
            CASE
                WHEN total_orders > 1 THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0) * 100,
        0
    ) AS repeat_rate

FROM customer_orders
"""

repeat_rate = run_query(
    repeat_query,
    params
)["repeat_rate"].iloc[0]

def format_currency(value):

    if abs(value) >= 10000000:
        return f"₹{value / 10000000:,.2f} Cr"

    elif abs(value) >= 100000:
        return f"₹{value / 100000:,.2f} L"

    else:
        return f"₹{value:,.2f}"

st.subheader("Key Performance Indicators")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Revenue",
    format_currency(kpi["revenue"]),
    border=True
)

col2.metric(
    "Total Profit",
    format_currency(kpi["profit"]),
    border=True
)

col3.metric(
    "Delivered Orders",
    f"{int(kpi['delivered_orders']):,}",
    border=True
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Order Value",
    format_currency(kpi["aov"]),
    border=True
)

col5.metric(
    "Profit Margin",
    f"{kpi['profit_margin']:.2f}%",
    border=True
)

col6.metric(
    "Repeat Customer Rate",
    f"{repeat_rate:.2f}%",
    border=True
)

st.divider()

base_join = """
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
JOIN customers c
    ON s.customer_id = c.customer_id
JOIN stores st
    ON s.store_id = st.store_id
"""

colors = [
    "#7023A0",
    "#8B2FC9",
    "#A855F7",
    "#C084FC",
    "#D8B4FE",
    "#E9D5FF"
]

st.subheader("Sales Performance Analysis")

monthly_query = f"""
SELECT
    DATE_FORMAT(s.order_date_time, '%Y-%m') AS month,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit
{base_join}
WHERE {where_clause}
GROUP BY month
ORDER BY month
"""

monthly_df = run_query(monthly_query, params)

fig = px.line(
    monthly_df,
    x="month",
    y=["revenue", "profit"],
    markers=True,
    title="Monthly Revenue and Profit Trend",
    color_discrete_sequence=colors,
    labels={
        "month": "Month",
        "value": "Amount (₹)",
        "variable": "Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

mom_query = f"""
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(s.order_date_time, '%Y-%m') AS month,
        SUM(s.net_amount) AS revenue
    {base_join}
    WHERE {where_clause}
    GROUP BY month
),
previous_sales AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_revenue
    FROM monthly_sales
)
SELECT
    month,
    revenue,
    ROUND(
        (revenue - previous_revenue) /
        NULLIF(previous_revenue, 0) * 100,
        2
    ) AS growth
FROM previous_sales
ORDER BY month
"""

mom_df = run_query(mom_query, params)

mom_df = mom_df.dropna(subset=["growth"])

mom_df["performance"] = mom_df["growth"].apply(
    lambda x: "Positive" if x >= 0 else "Negative"
)

fig = px.bar(
    mom_df,
    x="month",
    y="growth",
    color="performance",
    title="Month-over-Month Revenue Growth",
    color_discrete_map={
        "Positive": "#8B2FC9",
        "Negative": "#EF4444"
    },
    labels={
        "month": "Month",
        "growth": "Revenue Growth (%)"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Product Category Analysis")

category_query = f"""
SELECT
    p.category,
    SUM(s.quantity) AS quantity_sold,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit,
    ROUND(
        SUM(s.net_amount) /
        NULLIF(SUM(SUM(s.net_amount)) OVER (), 0)
        * 100, 2
    ) AS revenue_contribution
{base_join}
WHERE {where_clause}
GROUP BY p.category
ORDER BY revenue DESC
"""

category_df = run_query(category_query, params)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        category_df,
        x="revenue",
        y="category",
        orientation="h",
        title="Category-wise Revenue",
        color_discrete_sequence=[purple],
        hover_data=["profit", "quantity_sold"],
        labels={
            "revenue": "Revenue (₹)",
            "category": "Category"
        }
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    if (
        not category_df.empty
        and (category_df["revenue"] >= 0).all()
        and category_df["revenue"].sum() > 0
    ):
        fig = px.pie(
            category_df,
            names="category",
            values="revenue",
            hole=0.5,
            title="Category-wise Revenue Contribution",
            color_discrete_sequence=colors
        )

        fig.update_traces(
            textinfo="percent+label"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.dataframe(
            category_df[["category", "revenue_contribution"]],
            use_container_width=True
        )

st.divider()

st.subheader("Customer Behaviour Analysis")

segment_query = f"""
SELECT
    c.customer_segment,
    COUNT(DISTINCT s.customer_id) AS customers,
    COUNT(*) AS total_orders,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit
{base_join}
WHERE {where_clause}
GROUP BY c.customer_segment
ORDER BY revenue DESC
"""

segment_df = run_query(segment_query, params)

payment_query = f"""
SELECT
    pm.payment_method,
    COUNT(*) AS total_orders,
    SUM(s.net_amount) AS revenue
{base_join}
JOIN payments pm
    ON s.payment_id = pm.payment_id
WHERE {where_clause}
GROUP BY pm.payment_method
ORDER BY total_orders DESC
"""

payment_df = run_query(payment_query, params)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        segment_df,
        x="customer_segment",
        y=["revenue", "profit"],
        barmode="group",
        title="Customer Segment Performance",
        color_discrete_sequence=colors,
        labels={
            "customer_segment": "Customer Segment",
            "value": "Amount (₹)",
            "variable": "Metric"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.pie(
        payment_df,
        names="payment_method",
        values="total_orders",
        hole=0.5,
        title="Payment Method Preferences",
        color_discrete_sequence=colors
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Promotion Performance Analysis")

promotion_query = f"""
SELECT
    pr.promotion_type,
    COUNT(*) AS total_orders,
    SUM(s.discount_amount) AS total_discount,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit,
    ROUND(
        SUM(s.order_profit) /
        NULLIF(SUM(s.net_amount), 0) * 100,
        2
    ) AS profit_margin
{base_join}
JOIN promotions pr
    ON s.promotion_id = pr.promotion_id
WHERE {where_clause}
GROUP BY pr.promotion_type
ORDER BY profit DESC
"""

promotion_df = run_query(promotion_query, params)

fig = px.bar(
    promotion_df,
    x="promotion_type",
    y=["revenue", "profit"],
    barmode="group",
    title="Promotion-wise Revenue and Profit",
    color_discrete_sequence=colors,
    hover_data=["total_discount", "profit_margin"],
    labels={
        "promotion_type": "Promotion Type",
        "value": "Amount (₹)",
        "variable": "Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("High-Value Customer Analysis")

customer_query = f"""
WITH customer_sales AS (
    SELECT
        s.customer_id,
        c.customer_segment,
        COUNT(*) AS total_orders,
        SUM(s.net_amount) AS total_spending,
        SUM(s.order_profit) AS total_profit
    {base_join}
    WHERE {where_clause}
    GROUP BY s.customer_id, c.customer_segment
),
ranked_customers AS (
    SELECT *,
        NTILE(10) OVER (
            ORDER BY total_spending DESC, customer_id
        ) AS customer_group
    FROM customer_sales
)
SELECT
    customer_id,
    customer_segment,
    total_orders,
    ROUND(total_spending, 2) AS total_spending,
    ROUND(total_profit, 2) AS total_profit
FROM ranked_customers
WHERE customer_group = 1
ORDER BY total_spending DESC
"""

customer_df = run_query(customer_query, params)

st.caption(
    "Top approximately 10% of purchasing customers "
    "based on spending within the selected filters."
)

st.dataframe(
    customer_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "customer_id": "Customer ID",
        "customer_segment": "Customer Segment",
        "total_orders": "Total Orders",
        "total_spending": st.column_config.NumberColumn(
            "Total Spending",
            format="₹%.2f"
        ),
        "total_profit": st.column_config.NumberColumn(
            "Total Profit",
            format="₹%.2f"
        )
    }
)

render_chatbot()