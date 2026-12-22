import streamlit as st
from textwrap import dedent

def apply_styles():

    st.markdown("""
    <style>

    /* Main page */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1600px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F5EEFC;
        border-right: 1px solid #E9D5FF;
    }

    /* Main headings */
    h1 {
        color: #7023A0 !important;
        font-weight: 750 !important;
    }

    h2, h3 {
        color: #7023A0 !important;
    }

    /* KPI cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E9D5FF;
        border-left: 5px solid #8B2FC9;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0px 3px 10px rgba(112,35,160,0.06);
    }

    /* KPI values */
    [data-testid="stMetricValue"] {
        color: #7023A0;
        font-size: 30px;
        font-weight: 700;
    }

   /* Charts */
[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF;
    border: none;
    padding: 0 !important;
    margin: 0;
    width: 100% !important;
    min-width: 0;
    box-sizing: border-box;
}

    /* Buttons */
    .stButton > button {
        background-color: #8B2FC9;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #7023A0;
        color: white;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background-color: #F9F5FF;
        border-radius: 12px;
        padding: 12px;
    }

    /* Divider */
    hr {
        border-color: #E9D5FF;
    }

    </style>
    """, unsafe_allow_html=True)

def dashboard_header(title, subtitle):

    st.markdown(dedent(f"""
    <div style="background: linear-gradient(120deg, #7023A0, #8B2FC9); padding: 25px 30px; border-radius: 14px; margin-bottom: 25px; color: white;">
    <div style="font-size: 13px; letter-spacing: 2px; color: #E9D5FF;">
    ZEPTO RETAIL INTELLIGENCE
    </div>
    <div style="font-size: 30px; font-weight: 700; margin-top: 8px;">
    {title}
    </div>
    <div style="font-size: 15px; margin-top: 6px; color: #F5EEFC;">
    {subtitle}
    </div>
    </div>
    """).strip(), unsafe_allow_html=True)

def display_chart(fig, height=450):

    fig.update_layout(
        autosize=True,
        width=None,
        height=height,

        margin=dict(
            l=60,
            r=40,
            t=70,
            b=80,
            autoexpand=True
        ),

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            size=12,
            color="#374151"
        ),

        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
            title_text="",
            font=dict(size=12)
        )
    )

    fig.update_xaxes(automargin=True)

    fig.update_yaxes(
        automargin=True,
        gridcolor="#F0EAF5"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "responsive": True,
            "scrollZoom": False,
            "displayModeBar": True
        }
    )