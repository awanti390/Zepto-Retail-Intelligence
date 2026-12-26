
import streamlit as st
from styles import apply_styles
from textwrap import dedent

st.set_page_config(
    page_title="Zepto Retail Intelligence",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

# Homepage styling
st.markdown("""
<style>

.hero-section {
    background: linear-gradient(120deg, #4C1475, #7023A0, #9333EA);
    padding: 40px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero-tag {
    font-size: 12px;
    letter-spacing: 2px;
    color: #E9D5FF;
    font-weight: 600;
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    margin-top: 12px;
}

.hero-subtitle {
    font-size: 22px;
    font-weight: 500;
    margin-top: 8px;
}

.hero-description {
    font-size: 15px;
    color: #F5EEFC;
    line-height: 1.8;
    margin-top: 15px;
    max-width: 1000px;
}

.stat-card {
    background: #F5EEFC;
    border: 1px solid #E9D5FF;
    border-radius: 12px;
    padding: 22px;
    text-align: center;
    margin-bottom: 15px;
}

.stat-value {
    font-size: 32px;
    font-weight: 750;
    color: #7023A0;
}

.stat-label {
    font-size: 14px;
    color: #6B7280;
    margin-top: 5px;
}

.section-card {
    background: white;
    border: 1px solid #E9D5FF;
    border-radius: 14px;
    padding: 24px;
    min-height: 230px;
    box-shadow: 0 4px 15px rgba(112, 35, 160, 0.05);
}

.card-title {
    font-size: 21px;
    font-weight: 700;
    color: #7023A0;
    margin-bottom: 12px;
}

.card-description {
    font-size: 15px;
    color: #4B5563;
    line-height: 1.8;
}

.ai-section {
    background: linear-gradient(120deg, #F5EEFC, #FAF5FF);
    border: 1px solid #E9D5FF;
    border-radius: 15px;
    padding: 25px;
    margin-top: 15px;
    margin-bottom: 20px;
}

.tech-tag {
    display: inline-block;
    background: #F5EEFC;
    color: #7023A0;
    padding: 9px 16px;
    border-radius: 8px;
    margin: 5px;
    font-size: 14px;
    font-weight: 600;
}

.footer {
    text-align: center;
    color: #6B7280;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# Hero section
st.markdown(dedent("""
<div class="hero-section">
    <div class="hero-tag">
        QUICK COMMERCE · BUSINESS INTELLIGENCE · GENERATIVE AI
    </div>
    <div class="hero-title">
        Zepto Retail Intelligence
    </div>
    <div class="hero-subtitle">
        Turning Retail Data into Smarter Business Decisions
    </div>
    <div class="hero-description">
        An end-to-end retail analytics platform that transforms
        transactional data into meaningful business insights,
        helping decision-makers understand sales performance,
        customer behaviour, profitability and operational efficiency.
    </div>
</div>
""").strip(), unsafe_allow_html=True)


# Dataset overview
col1, col2, col3, col4 = st.columns(4)

def stat_card(value, label):
    st.markdown(dedent(f"""
    <div class="stat-card">
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """).strip(), unsafe_allow_html=True)

with col1:
    stat_card("313K+", "Retail Transactions")

with col2:
    stat_card("25,000", "Customers")

with col3:
    stat_card("2,200", "Products")

with col4:
    stat_card("180", "Retail Stores")

st.caption("Dataset coverage: January 2023 – April 2025")

st.divider()


# Business problem and solution
st.subheader("Understanding the Business")

col1, col2 = st.columns(2)

with col1:
    st.markdown(dedent("""
    <div class="section-card">
        <div class="card-title">🎯 Business Problem</div>
        <div class="card-description">
            Quick-commerce businesses generate large volumes of
            transactional data across multiple stores, products
            and customer segments.
            <br><br>
            Without centralized analytics, identifying revenue
            fluctuations, low profitability, ineffective promotions,
            delivery inefficiencies and unsuccessful orders becomes
            challenging.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

with col2:
    st.markdown(dedent("""
    <div class="section-card">
        <div class="card-title">💡 Our Solution</div>
        <div class="card-description">
            This project integrates data processing, relational
            databases, advanced SQL, interactive dashboards and
            Generative AI into a centralized analytics platform.
            <br><br>
            It enables users to monitor business KPIs, identify
            performance gaps, investigate trends and support
            data-driven business decisions.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

st.divider()


# Dashboard overview
st.subheader("Explore Business Intelligence")

st.caption(
    "Two analytical dashboards designed to address "
    "different aspects of retail business performance."
)

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):

        st.markdown("### 📊 Sales & Customer Intelligence")

        st.write(
            "Understand how sales, customer behaviour, "
            "product performance and promotions contribute "
            "to overall business profitability."
        )

        st.markdown("""
        **Key Analysis Areas**

        - Revenue and profitability trends
        - Month-over-month revenue growth
        - Product category performance
        - Customer segmentation and retention
        - High-value customer identification
        - Promotion and payment analysis
        """)

        st.markdown("""
        **Business Importance**

        Helps businesses identify revenue opportunities,
        understand customer purchasing patterns and
        optimize product and promotional strategies.
        """)

        if st.button(
            "Explore Sales Dashboard →",
            key="sales_navigation",
            use_container_width=True
        ):
            st.switch_page("pages/sales_dashboard.py")


with col2:
    with st.container(border=True):

        st.markdown("### 🏪 Store & Operations Intelligence")

        st.write(
            "Understand store-level performance, delivery "
            "operations, operational expenses and order "
            "fulfilment efficiency."
        )

        st.markdown("""
        **Key Analysis Areas**

        - Store and city performance
        - Delivery efficiency and trends
        - Cancellation and return rates
        - Peak ordering hours
        - Operational cost analysis
        - Store productivity
        """)

        st.markdown("""
        **Business Importance**

        Helps businesses identify operational bottlenecks,
        investigate unsuccessful orders, improve resource
        allocation and control operational expenses.
        """)

        if st.button(
            "Explore Operations Dashboard →",
            key="operations_navigation",
            use_container_width=True
        ):
            st.switch_page("pages/store_dashboard.py")

st.divider()


# Business value
st.subheader("Business Value & Decision Support")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("#### 📈 Revenue Growth")
    st.write(
        "Identify sales trends, high-performing categories "
        "and opportunities to improve profitability."
    )

with col2:
    st.markdown("#### 👥 Customer Intelligence")
    st.write(
        "Understand purchasing behaviour, customer segments "
        "and opportunities to improve customer retention."
    )

with col3:
    st.markdown("#### ⚡ Operational Efficiency")
    st.write(
        "Monitor delivery performance, store productivity "
        "and operational costs to identify improvement areas."
    )

st.divider()


# GenAI overview
st.markdown(dedent("""
<div class="ai-section">
    <div class="card-title">
        🤖 AI-Powered Business Intelligence
    </div>
    <div class="card-description">
        The integrated GenAI assistant allows users to interact
        with retail data using natural language. It converts
        business questions into SQL queries, retrieves relevant
        results and generates understandable business insights.
        <br><br>
        This reduces the dependency on manually writing SQL
        queries and makes data exploration more accessible.
        <br><br>
        <b>Example business questions:</b>
        <ul>
            <li>Which product category generates the highest profit?</li>
            <li>Which city has the highest cancellation rate?</li>
            <li>Which stores have the highest operational costs?</li>
            <li>Which customer segment generates the most revenue?</li>
        </ul>
        The AI assistant is available inside both dashboards.
    </div>
</div>
""").strip(), unsafe_allow_html=True)


# Technology stack
st.subheader("Technology Stack")

technologies = [
    "Python",
    "Pandas",
    "MySQL",
    "Advanced SQL",
    "Streamlit",
    "Plotly",
    "SQLAlchemy",
    "Groq API",
    "Generative AI",
    "GitHub"
]

tech_html = "".join(
    f'<span class="tech-tag">{tech}</span>'
    for tech in technologies
)

st.markdown(tech_html, unsafe_allow_html=True)

st.divider()


# Footer
st.markdown(dedent("""
<div class="footer">
    <b>Designed & Developed by Awanti Dumbhare</b>
    <br><br>
    End-to-End Data Analytics | Business Intelligence | Generative AI
    <br><br>
    Independent educational portfolio project.
    Not affiliated with Zepto.
</div>
""").strip(), unsafe_allow_html=True)
