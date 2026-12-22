import streamlit as st
import pandas as pd
import plotly.express as px
from chatbot.chat_ui import render_chatbot
from sqlalchemy import text
from database import engine
from styles import apply_styles, dashboard_header

st.set_page_config(
    page_title="Store & Operations Intelligence",
    page_icon="🏪",
    layout="wide"
)
apply_styles()

dashboard_header(
    "Store & Operations Intelligence",
    "Monitor store performance and operational efficiency"
)

purple = "#8B2FC9"

colors = [
    "#7023A0",
    "#8B2FC9",
    "#A855F7",
    "#C084FC",
    "#D8B4FE",
    "#E9D5FF"
]

@st.cache_data(ttl=600)
def run_query(query, params=None):

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection,
            params=params
        )

def format_currency(value):

    if abs(value) >= 10000000:
        return f"₹{value / 10000000:,.2f} Cr"

    elif abs(value) >= 100000:
        return f"₹{value / 100000:,.2f} L"

    else:
        return f"₹{value:,.2f}"

dates = run_query("""
SELECT
    MIN(DATE(order_date_time)) AS min_date,
    MAX(DATE(order_date_time)) AS max_date
FROM sales
""")

min_date = dates["min_date"].iloc[0]
max_date = dates["max_date"].iloc[0]

store_data = run_query("""
SELECT
    store_id,
    store_name,
    city
FROM stores
ORDER BY store_name
""")

cities = sorted(
    store_data["city"].dropna().unique().tolist()
)

st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

city = st.sidebar.selectbox(
    "Select City",
    ["All"] + cities
)

if city == "All":
    available_stores = store_data

else:
    available_stores = store_data[
        store_data["city"] == city
    ]

store_options = {
    row["store_id"]: row["store_name"]
    for _, row in available_stores.iterrows()
}

store = st.sidebar.selectbox(
    "Select Store",
    [None] + list(store_options.keys()),
    format_func=lambda x: (
        "All" if x is None
        else f"{store_options[x]} ({x})"
    )
)

if len(date_range) != 2:
    st.warning("Please select a complete date range.")
    st.stop()

start_date, end_date = date_range

conditions = [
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

if store is not None:
    conditions.append("st.store_id = :store")
    params["store"] = store

where_clause = " AND ".join(conditions)

base_join = """
FROM sales s
JOIN stores st
    ON s.store_id = st.store_id
"""

kpi_query = f"""
SELECT
    COUNT(*) AS total_orders,

    COUNT(DISTINCT s.store_id) AS active_stores,

    COALESCE(
        AVG(
            CASE
                WHEN s.order_status = 'Delivered'
                THEN s.delivery_minutes
            END
        ), 0
    ) AS avg_delivery_time,

    COALESCE(
        SUM(
            CASE
                WHEN s.order_status = 'Cancelled'
                THEN 1 ELSE 0
            END
        ) / NULLIF(COUNT(*), 0) * 100,
        0
    ) AS cancellation_rate,

    COALESCE(
        SUM(
            CASE
                WHEN s.order_status = 'Returned'
                THEN 1 ELSE 0
            END
        ) / NULLIF(COUNT(*), 0) * 100,
        0
    ) AS return_rate

{base_join}
WHERE {where_clause}
"""

kpi = run_query(kpi_query, params).iloc[0]

employee_query = f"""
WITH store_performance AS (

    SELECT
        st.store_id,
        st.employee_count,

        SUM(
            CASE
                WHEN s.order_status = 'Delivered'
                THEN s.net_amount
                ELSE 0
            END
        ) AS revenue

    {base_join}
    WHERE {where_clause}

    GROUP BY
        st.store_id,
        st.employee_count
)

SELECT
    COALESCE(
        SUM(revenue) /
        NULLIF(SUM(employee_count), 0),
        0
    ) AS revenue_per_employee

FROM store_performance
"""

revenue_per_employee = run_query(
    employee_query,
    params
)["revenue_per_employee"].iloc[0]

st.subheader("Key Performance Indicators")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Orders",
    f"{int(kpi['total_orders']):,}",
    border=True
)

col2.metric(
    "Active Stores",
    f"{int(kpi['active_stores']):,}",
    border=True
)

col3.metric(
    "Average Delivery Time",
    f"{kpi['avg_delivery_time']:.2f} Min",
    border=True
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Cancellation Rate",
    f"{kpi['cancellation_rate']:.2f}%",
    border=True
)

col5.metric(
    "Return Rate",
    f"{kpi['return_rate']:.2f}%",
    border=True
)

col6.metric(
    "Revenue per Employee",
    format_currency(revenue_per_employee),
    border=True
)

st.caption(
    "Revenue per employee uses available employee "
    "counts for stores with orders in the selected period."
)

st.divider()

st.subheader("Store Performance Analysis")

top_store_query = f"""
SELECT
    st.store_id,
    st.store_name,
    st.city,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit,
    COUNT(*) AS delivered_orders

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'

GROUP BY
    st.store_id,
    st.store_name,
    st.city

ORDER BY revenue DESC
LIMIT 10
"""

top_store_df = run_query(
    top_store_query,
    params
)

top_store_df["store_label"] = (
    top_store_df["store_name"] +
    " (" + top_store_df["store_id"] + ")"
)

fig = px.bar(
    top_store_df,
    x="revenue",
    y="store_label",
    orientation="h",
    title="Top 10 Stores by Revenue",
    color_discrete_sequence=[purple],
    hover_data=[
        "city",
        "profit",
        "delivered_orders"
    ],
    labels={
        "revenue": "Revenue (₹)",
        "store_label": "Store"
    }
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)

city_query = f"""
SELECT
    st.city,
    COUNT(DISTINCT st.store_id) AS active_stores,
    SUM(s.net_amount) AS revenue,
    SUM(s.order_profit) AS profit

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'

GROUP BY st.city
ORDER BY revenue DESC
"""

city_df = run_query(city_query, params)

fig = px.bar(
    city_df,
    x="city",
    y=["revenue", "profit"],
    barmode="group",
    title="City-wise Revenue and Profit",
    color_discrete_sequence=colors,
    hover_data=["active_stores"],
    labels={
        "city": "City",
        "value": "Amount (₹)",
        "variable": "Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Order & Delivery Performance")

status_query = f"""
SELECT
    s.order_status,
    COUNT(*) AS total_orders

{base_join}

WHERE {where_clause}

GROUP BY s.order_status
"""

status_df = run_query(status_query, params)

delivery_query = f"""
SELECT
    CASE
        WHEN s.delivery_minutes <= 10
            THEN 'Very Fast'
        WHEN s.delivery_minutes <= 20
            THEN 'Fast'
        WHEN s.delivery_minutes <= 30
            THEN 'Moderate'
        ELSE 'Slow'
    END AS delivery_category,

    COUNT(*) AS total_orders

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'
AND s.delivery_minutes > 0

GROUP BY delivery_category
"""

delivery_df = run_query(
    delivery_query,
    params
)

col1, col2 = st.columns(2)

with col1:

    fig = px.pie(
        status_df,
        names="order_status",
        values="total_orders",
        hole=0.5,
        title="Order Status Distribution",
        color="order_status",
        color_discrete_map={
            "Delivered": "#8B2FC9",
            "Cancelled": "#EF4444",
            "Returned": "#F59E0B"
        }
    )

    fig.update_traces(
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    fig = px.bar(
        delivery_df,
        x="delivery_category",
        y="total_orders",
        title="Delivery Speed Distribution",
        color_discrete_sequence=[purple],
        category_orders={
            "delivery_category": [
                "Very Fast",
                "Fast",
                "Moderate",
                "Slow"
            ]
        },
        labels={
            "delivery_category": "Delivery Speed",
            "total_orders": "Orders"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

delivery_trend_query = f"""
SELECT
    DATE_FORMAT(
        s.order_date_time, '%Y-%m'
    ) AS month,

    ROUND(
        AVG(s.delivery_minutes), 2
    ) AS avg_delivery_time

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'

GROUP BY month
ORDER BY month
"""

delivery_trend_df = run_query(
    delivery_trend_query,
    params
)

fig = px.line(
    delivery_trend_df,
    x="month",
    y="avg_delivery_time",
    markers=True,
    title="Monthly Average Delivery Time",
    color_discrete_sequence=[purple],
    labels={
        "month": "Month",
        "avg_delivery_time": "Delivery Time (Minutes)"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Cancellation & Return Analysis")

rate_query = f"""
SELECT
    DATE_FORMAT(
        s.order_date_time, '%Y-%m'
    ) AS month,

    ROUND(
        SUM(
            CASE
                WHEN s.order_status = 'Cancelled'
                THEN 1 ELSE 0
            END
        ) / COUNT(*) * 100, 2
    ) AS cancellation_rate,

    ROUND(
        SUM(
            CASE
                WHEN s.order_status = 'Returned'
                THEN 1 ELSE 0
            END
        ) / COUNT(*) * 100, 2
    ) AS return_rate

{base_join}

WHERE {where_clause}

GROUP BY month
ORDER BY month
"""

rate_df = run_query(rate_query, params)

fig = px.line(
    rate_df,
    x="month",
    y=["cancellation_rate", "return_rate"],
    markers=True,
    title="Monthly Cancellation and Return Rates",
    color_discrete_sequence=[
        "#EF4444",
        "#F59E0B"
    ],
    labels={
        "month": "Month",
        "value": "Rate (%)",
        "variable": "Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Order Demand Analysis")

hour_query = f"""
SELECT
    HOUR(s.order_date_time) AS order_hour,
    COUNT(*) AS total_orders

{base_join}

WHERE {where_clause}

GROUP BY order_hour
ORDER BY order_hour
"""

hour_df = run_query(hour_query, params)

fig = px.bar(
    hour_df,
    x="order_hour",
    y="total_orders",
    title="Peak Ordering Hours",
    color_discrete_sequence=[purple],
    labels={
        "order_hour": "Hour of the Day",
        "total_orders": "Total Orders"
    }
)

fig.update_xaxes(dtick=1)

st.plotly_chart(fig, use_container_width=True)

demand_query = f"""
SELECT
    WEEKDAY(s.order_date_time) AS order_day,
    HOUR(s.order_date_time) AS order_hour,
    COUNT(*) AS total_orders

{base_join}

WHERE {where_clause}

GROUP BY order_day, order_hour
"""

demand_df = run_query(demand_query, params)

demand_pivot = demand_df.pivot(
    index="order_day",
    columns="order_hour",
    values="total_orders"
)

demand_pivot = demand_pivot.reindex(
    index=range(7),
    columns=range(24)
).fillna(0)

demand_pivot.index = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

fig = px.imshow(
    demand_pivot,
    color_continuous_scale="Purples",
    aspect="auto",
    title="Order Demand by Day and Hour",
    labels={
        "x": "Hour of the Day",
        "y": "Day of the Week",
        "color": "Orders"
    }
)

fig.update_xaxes(dtick=1)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Operational Cost Analysis")

cost_query = f"""
SELECT
    st.city,
    SUM(s.operation_charges) AS operational_charges,
    SUM(s.order_profit) AS profit,
    AVG(s.operation_charges) AS avg_operation_charge

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'

GROUP BY st.city
ORDER BY operational_charges DESC
"""

cost_df = run_query(cost_query, params)

fig = px.bar(
    cost_df,
    x="city",
    y=["operational_charges", "profit"],
    barmode="group",
    title="Operational Charges vs Profit by City",
    color_discrete_sequence=[
        "#C084FC",
        "#7023A0"
    ],
    hover_data=["avg_operation_charge"],
    labels={
        "city": "City",
        "value": "Amount (₹)",
        "variable": "Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Store Productivity Analysis")

productivity_query = f"""
SELECT
    st.store_id,
    st.store_name,
    st.city,
    st.employee_count,

    COUNT(*) AS delivered_orders,

    ROUND(
        SUM(s.net_amount), 2
    ) AS revenue,

    ROUND(
        SUM(s.order_profit), 2
    ) AS profit,

    ROUND(
        SUM(s.net_amount) /
        NULLIF(st.employee_count, 0), 2
    ) AS revenue_per_employee,

    ROUND(
        AVG(s.delivery_minutes), 2
    ) AS avg_delivery_time

{base_join}

WHERE {where_clause}
AND s.order_status = 'Delivered'

GROUP BY
    st.store_id,
    st.store_name,
    st.city,
    st.employee_count

ORDER BY revenue_per_employee DESC
"""

productivity_df = run_query(
    productivity_query,
    params
)



st.markdown("#### Detailed Store Performance")

st.dataframe(
    productivity_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "store_id": "Store ID",
        "store_name": "Store Name",
        "city": "City",
        "employee_count": "Employees",
        "delivered_orders": "Delivered Orders",

        "revenue": st.column_config.NumberColumn(
            "Revenue",
            format="₹%.2f"
        ),

        "profit": st.column_config.NumberColumn(
            "Profit",
            format="₹%.2f"
        ),

        "revenue_per_employee":
            st.column_config.NumberColumn(
                "Revenue per Employee",
                format="₹%.2f"
            ),

        "avg_delivery_time":
            st.column_config.NumberColumn(
                "Avg. Delivery Time",
                format="%.2f min"
            )
    }
)

st.divider()

st.caption(
    "Zepto Retail Intelligence | "
    "Store & Operations Analytics"
)

render_chatbot()