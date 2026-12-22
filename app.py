import streamlit as st
from styles import apply_styles

st.set_page_config(
    page_title="Zepto Retail Intelligence",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)
apply_styles()

st.title("Zepto Retail Intelligence")

st.subheader(
    "End-to-End Business Analytics with GenAI"
)

st.markdown("""
Welcome to the Zepto Retail Intelligence platform.

This application provides interactive business analytics
to understand sales, customer behaviour, profitability,
store performance and delivery operations.
""")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Sales & Customer Intelligence")

    st.write("""
    Analyse revenue, profitability, customer behaviour,
    product categories and promotion performance.
    """)

    st.page_link(
        "pages/sales_dashboard.py",
        label="Open Sales Dashboard",
        icon="📊"
    )

with col2:
    st.markdown("### Store & Operations Intelligence")

    st.write("""
    Analyse store productivity, delivery performance,
    order cancellations and operational efficiency.
    """)

    st.page_link(
        "pages/store_dashboard.py",
        label="Open Operations Dashboard",
        icon="🏪"
    )

st.divider()

st.caption(
    "Zepto Retail Analytics | Portfolio Project"
)