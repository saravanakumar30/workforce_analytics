import base64
import os
from datetime import date, datetime
from pathlib import Path

import requests

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st

from st_aggrid import AgGrid, GridOptionsBuilder

from analysis import (
    prepare_data,
    calculate_kpis,
    monthly_attendance,
    department_attendance,
    overtime_summary,
    utilization_summary,
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Employee Workforce Analytics",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# MIDNIGHT NAVY + ELECTRIC TEAL DARK THEME
# =====================================================

st.markdown(
    """
    <style>
    :root {
        --page-bg: #101820;
        --panel-bg: #1B2935;
        --panel-bg-light: #223442;
        --panel-border: #355064;
        --accent: #00D4C7;
        --accent-light: #7CE7E2;
        --text-main: #EAF2F5;
        --text-muted: #AABBC6;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 5%, rgba(91, 39, 59, .42), transparent 34%),
            radial-gradient(circle at 95% 90%, rgba(91, 39, 59, .30), transparent 32%),
            linear-gradient(135deg, #0B1219, #101820 55%, #182633);
        color: var(--text-main);
    }

    [data-testid="stMain"] {
        background: transparent !important;
    }

/* FIX: Prevent dashboard page titles from being cut off */
[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 3.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1600px;
    overflow: visible !important;
}

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B2935, #101820) !important;
        border-right: 1px solid #45677D;
    }

    [data-testid="stSidebar"] * {
        color: #EAF2F5;
    }

    [data-testid="stHeader"] {
        background: rgba(16, 12, 16, .96) !important;
    }

    h1, h2, h3, h4 {
        color: var(--text-main) !important;
        font-weight: 750 !important;
    }

    p, label, [data-testid="stCaptionContainer"] {
        color: #B8C8D2;
    }

.main-header {
    color: var(--accent-light);
    font-size: 32px;
    font-weight: 800;
    line-height: 1.4;
    padding-top: 5px;
    margin-top: 0;
    margin-bottom: 8px;
    overflow: visible;
}

    .sub-header {
        color: var(--text-muted);
        font-size: 15px;
        margin-bottom: 18px;
    }


/* =========================================
   KPI CARDS - ELECTRIC TEAL GLOW + MOVING TOP LINE
   ========================================= */

[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;

    background: linear-gradient(145deg, #223442, #172530) !important;
    border: 1px solid #355064 !important;
    border-radius: 15px !important;

    padding: 17px 18px !important;
    min-height: 112px;

    box-shadow:
        0 6px 18px rgba(0, 0, 0, 0.22),
        0 0 8px rgba(213, 138, 145, 0.08);

    transition:
        transform 0.3s ease,
        border-color 0.3s ease,
        box-shadow 0.3s ease;
}

/* Moving glowing line along the top border */
[data-testid="stMetric"]::before {
    content: "";
    position: absolute;
    top: 0;
    left: -45%;

    width: 45%;
    height: 3px;

    background: linear-gradient(
        90deg,
        transparent,
        #00D4C7,
        #D8FFFC,
        #7CE7E2,
        transparent
    );

    box-shadow: 0 0 10px #7CE7E2,
                0 0 20px rgba(230, 164, 155, 0.65);

animation: kpiMovingGlow 3s linear infinite;
    pointer-events: none;
    z-index: 2;
}

/* Moving line animation */
@keyframes kpiMovingGlow {
    0% {
        left: -45%;
    }

    100% {
        left: 100%;
    }
}

/* KPI hover glow */
[data-testid="stMetric"]:hover {
    border-color: #7CE7E2 !important;

    box-shadow:
        0 0 8px rgba(230, 164, 155, 0.55),
        0 0 20px rgba(230, 164, 155, 0.30),
        0 0 35px rgba(213, 138, 145, 0.20);

    transform: translateY(-4px);
}

/* KPI labels */
[data-testid="stMetricLabel"] {
    color: #B8C8D2 !important;
}

/* KPI values */
[data-testid="stMetricValue"] {
    color: #EAF2F5 !important;
    font-weight: 800 !important;
}

/* KPI delta */
[data-testid="stMetricDelta"] {
    color: #7CE7E2 !important;
}


/* =========================================
   CHART CARDS - PROPER BORDER CONTAINMENT
   ========================================= */

/* Outer card surrounding each Plotly chart */
div[data-testid="stVerticalBlockBorderWrapper"]:has(
    div[data-testid="stPlotlyChart"]
) {
    background: linear-gradient(
        145deg,
        #223442,
        #172530
    ) !important;

    border: 1px solid #355064 !important;
    border-radius: 15px !important;

    padding: 8px 10px 0px 10px !important;

    box-shadow:
        0 6px 18px rgba(0, 0, 0, 0.22);

    margin-bottom: 18px !important;

    overflow: hidden !important;
}

/* Remove the additional inner chart background and border */
div[data-testid="stPlotlyChart"] {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;

    padding: 0 !important;
    margin: 0 !important;

    box-shadow: none !important;
    overflow: hidden !important;
}

    /* Tables and dataframes */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid var(--panel-border);
        border-radius: 11px;
        overflow: hidden;
    }

    /* Inputs */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTextArea textarea {
        background: #1B2935 !important;
        color: var(--text-main) !important;
        border: 1px solid #45677D !important;
        border-radius: 8px !important;
    }

    [data-baseweb="select"] > div {
        background: #1B2935 !important;
        color: var(--text-main) !important;
        border-color: #45677D !important;
    }

    div[data-baseweb="popover"],
    div[data-baseweb="menu"] {
        background: #1B2935 !important;
    }

    div[data-baseweb="menu"] * {
        color: var(--text-main) !important;
    }

    /* Sidebar selectboxes: match the burgundy dashboard theme */
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #1B2935 !important;
        color: #EAF2F5 !important;
        border: 1px solid #45677D !important;
        border-radius: 9px !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] span,
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] svg {
        fill: #7CE7E2 !important;
        color: #7CE7E2 !important;
    }

    /* Dropdown menu and options (Streamlit/ BaseWeb portal) */
    body div[data-baseweb="popover"],
    body div[data-baseweb="popover"] > div,
    body div[data-baseweb="menu"],
    body ul[role="listbox"] {
        background-color: #111C25 !important;
        border: 1px solid #355064 !important;
    }

    body [role="listbox"] [role="option"],
    body [data-baseweb="menu"] [role="option"],
    body [data-baseweb="popover"] [role="option"] {
        background-color: #111C25 !important;
        color: #EAF2F5 !important;
        -webkit-text-fill-color: #EAF2F5 !important;
    }

    body [role="listbox"] [role="option"]:hover,
    body [data-baseweb="menu"] [role="option"]:hover,
    body [data-baseweb="popover"] [role="option"]:hover {
        background-color: #263B4B !important;
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
    }

    body [role="listbox"] [aria-selected="true"],
    body [data-baseweb="menu"] [aria-selected="true"],
    body [data-baseweb="popover"] [aria-selected="true"] {
        background-color: #263B4B !important;
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
    }

    /* Strong overrides for every Streamlit selectbox, including sidebar */
    [data-testid="stSidebar"] div[data-baseweb="select"] > div,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: #1B2935 !important;
        background-color: #1B2935 !important;
        border: 1px solid #45677D !important;
        border-radius: 9px !important;
        box-shadow: none !important;
    }

    [data-testid="stSidebar"] div[data-baseweb="select"] *,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
    }

    [data-testid="stSidebar"] div[data-baseweb="select"] svg,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
        fill: #7CE7E2 !important;
        color: #7CE7E2 !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #176B70, #238E91, #00D4C7) !important;
        color: #FFFFFF !important;
        border: 1px solid #7CE7E2 !important;
        border-radius: 10px !important;
        padding: 8px 20px !important;
        font-weight: 700 !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: linear-gradient(135deg, #238E91, #00D4C7) !important;
        border-color: #A5F4EF !important;
        transform: translateY(-2px);
    }

    [data-testid="stExpander"],
    [data-testid="stAlert"] {
        background: #172530 !important;
        border: 1px solid #45677D !important;
        border-radius: 10px !important;
        color: var(--text-main) !important;
    }

    .stCheckbox label,
    .stRadio label {
        color: #D0DCE2 !important;
    }

    hr {
        border-color: #355064 !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: #101820; }
    ::-webkit-scrollbar-thumb {
        background: #45677D;
        border-radius: 10px;
    }

    /* Home page hero and objective cards */
    .home-hero {
        text-align: center;
        padding: 28px 16px;
        margin-bottom: 25px;
        background: linear-gradient(135deg, rgba(58,32,43,.94), rgba(25,14,20,.94));
        border: 1px solid #45677D;
        border-radius: 18px;
        box-shadow: 0 8px 24px rgba(0,0,0,.25);
    }

    .home-hero-title {
        color: #EAF2F5;
        font-size: 36px;
        font-weight: 800;
        margin: 0 0 10px 0;
    }

    .home-hero-subtitle {
        color: #7CE7E2;
        font-size: 16px;
        font-weight: 650;
        margin: 0;
    }

    .home-description {
        color: #C4D2DA;
        font-size: 16px;
        line-height: 1.8;
        margin-bottom: 22px;
    }

    .objective-card {
        background: linear-gradient(145deg, #223442, #172530);
        border: 1px solid #45677D;
        border-radius: 15px;
        padding: 20px;
        min-height: 125px;
        margin-bottom: 14px;
        box-shadow: 0 6px 18px rgba(0,0,0,.20);
    }

    .objective-title {
        color: #7CE7E2;
        font-size: 18px;
        font-weight: 750;
        margin-bottom: 10px;
    }

    .objective-description {
        color: #D0DCE2;
        font-size: 14px;
        line-height: 1.65;
    }


    /* FINAL FIX: force the closed sidebar selectbox control to stay burgundy.
       The dropdown popup is rendered separately, so these rules target only
       the selectbox field shown when the menu is closed. */
    [data-testid="stSidebar"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {
        background: #1B2935 !important;
        background-color: #1B2935 !important;
        border-color: #45677D !important;
        color: #7CE7E2 !important;
        box-shadow: none !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] input::placeholder {
        background: #1B2935 !important;
        background-color: #1B2935 !important;
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
        caret-color: #7CE7E2 !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="select"] {
        background-color: #1B2935 !important;
    }

    /* LAST OVERRIDE: closed sidebar selectbox field.
       Streamlit renders the select control with nested BaseWeb divs;
       style the complete control surface so no white layer remains. */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"] > div {
        background: #1B2935 !important;
        background-color: #1B2935 !important;
        background-image: none !important;
        border-color: #45677D !important;
        color: #FFFFFF !important;
        box-shadow: none !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] input {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] svg {
        fill: #7CE7E2 !important;
        color: #7CE7E2 !important;
    }



    /* FINAL SIDEBAR READABILITY FIX: labels, selectboxes and date input */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] [data-testid="stSubheader"] {
        color: #EAF2F5 !important;
        -webkit-text-fill-color: #EAF2F5 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"] > div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"] > div > div {
        background-color: #1B2935 !important;
        background-image: none !important;
        border-color: #45677D !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"] * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stSelectbox"] svg {
        color: #7CE7E2 !important;
        fill: #7CE7E2 !important;
    }

    [data-testid="stSidebar"] [data-testid="stDateInput"] input,
    [data-testid="stSidebar"] [data-testid="stDateInput"] input:focus {
        background-color: #1B2935 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid #45677D !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [data-testid="stDateInput"] svg {
        color: #7CE7E2 !important;
        fill: #7CE7E2 !important;
    }

    /* NAVY BLUE SIDEBAR HEADINGS AND FILTER LABELS */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] .stSubheader,
    [data-testid="stSidebar"] .stMarkdown strong {
        color: #7CE7E2 !important;
        -webkit-text-fill-color: #7CE7E2 !important;
    }

    /* ATTENDANCE DATE RANGE - SIDEBAR */

[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background: #1B2935 !important;
    background-color: #1B2935 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #45677D !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}

/* Date input container */
[data-testid="stSidebar"] [data-testid="stDateInput"] > div,
[data-testid="stSidebar"] [data-testid="stDateInput"] > div > div {
    background-color: #1B2935 !important;
}

/* Calendar icon */
[data-testid="stSidebar"] [data-testid="stDateInput"] button,
[data-testid="stSidebar"] [data-testid="stDateInput"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Calendar popup */
[data-baseweb="calendar"] {
    background-color: #1B2935 !important;
    color: #FFFFFF !important;
}

[data-baseweb="calendar"] * {
    color: #FFFFFF !important;
}


/* =========================================
   TEXT INPUT BOX - FONT COLOR FIX
   ========================================= */

/* Input text color */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    color: #EAF2F5 !important;
    -webkit-text-fill-color: #EAF2F5 !important;
    font-size: 15px !important;
}

/* Placeholder text color */
.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #A9DCD9 !important;
    -webkit-text-fill-color: #A9DCD9 !important;
    opacity: 1 !important;
}

/* Input box background and border */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #223442 !important;
    border: 1px solid #45677D !important;
    border-radius: 9px !important;
}

/* Input focus effect */
.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border: 1px solid #7CE7E2 !important;
    box-shadow: 0 0 0 2px rgba(230, 164, 155, 0.20) !important;
}


    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# MIDNIGHT NAVY PLOTLY THEME - APPLY TO EVERY FIGURE
# =====================================================

DARK_BG = "#1B2935"
DARK_TEXT = "#EAF2F5"
DARK_COLORS = [
    "#00D4C7",
    "#38BDF8",
    "#A78BFA",
    "#FBBF24",
    "#FB7185",
    "#34D399",
]

dark_template = pio.templates["plotly_dark"]
dark_template.layout.paper_bgcolor = DARK_BG
dark_template.layout.plot_bgcolor = DARK_BG
dark_template.layout.font.color = DARK_TEXT
dark_template.layout.font.family = "Arial"
dark_template.layout.font.size = 13
dark_template.layout.title.font.color = "#7CE7E2"
dark_template.layout.title.font.size = 17
dark_template.layout.xaxis.gridcolor = "#304654"
dark_template.layout.yaxis.gridcolor = "#304654"
dark_template.layout.xaxis.zerolinecolor = "#557487"
dark_template.layout.yaxis.zerolinecolor = "#557487"
dark_template.layout.xaxis.tickfont.color = "#B8C8D2"
dark_template.layout.yaxis.tickfont.color = "#B8C8D2"
dark_template.layout.legend.font.color = DARK_TEXT
dark_template.layout.margin = dict(l=35, r=25, t=50, b=40)

px.defaults.template = dark_template
px.defaults.color_discrete_sequence = DARK_COLORS


def apply_chart_theme(fig):
    """Force the same midnight navy canvas, plot area, text and palette on every chart."""
    fig.update_layout(
        template=dark_template,
        paper_bgcolor=DARK_BG,
        plot_bgcolor=DARK_BG,
        font=dict(family="Arial", size=13, color=DARK_TEXT),
        colorway=DARK_COLORS,
        margin=dict(l=35, r=25, t=50, b=40),
        legend=dict(font=dict(color=DARK_TEXT)),
    )
    fig.update_xaxes(
        gridcolor="#304654",
        zerolinecolor="#557487",
        tickfont=dict(color="#B8C8D2"),
        title_font=dict(color=DARK_TEXT),
    )
    fig.update_yaxes(
        gridcolor="#304654",
        zerolinecolor="#557487",
        tickfont=dict(color="#B8C8D2"),
        title_font=dict(color=DARK_TEXT),
    )
    return fig


def show_chart(fig, key=None):
    """Display every Plotly chart inside a properly bordered card."""

    fig = apply_chart_theme(fig)

    with st.container(border=True):

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            config={
                "displayModeBar": False,
                "responsive": True,
            },
            key=key,
        )


# =====================================================
# DATA LOADING THROUGH FASTAPI
# =====================================================

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
API_TIMEOUT = (5, 45)  # connect timeout, response timeout


@st.cache_resource
def get_api_session():
    """Keep one HTTP connection pool for faster calls to the local API."""
    session = requests.Session()
    session.headers.update({"Accept": "application/json"})
    return session


def api_request(method, endpoint, **kwargs):
    """Send a request to FastAPI and return its JSON response."""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        response = get_api_session().request(
            method, url, timeout=API_TIMEOUT, **kwargs
        )
        response.raise_for_status()
        if response.content:
            return response.json()
        return {}
    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(
            "Cannot connect to FastAPI. Start the API first with: "
            "uvicorn main:app --reload"
        ) from error
    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "FastAPI did not respond within 45 seconds. Check that the API and MySQL are running."
        ) from error
    except requests.exceptions.HTTPError as error:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text
        raise RuntimeError(f"API error ({response.status_code}): {detail}") from error


@st.cache_data(ttl=1200, show_spinner="Loading workforce data...")
def get_data():
    """Load, prepare, and type-convert dashboard data once per cache refresh."""
    payload = api_request("GET", "/get-dashboard-data")
    raw = {
        table: pd.DataFrame(payload.get(table, []))
        for table in ("employees", "attendance", "leave", "overtime", "departments")
    }
    data = prepare_data(raw)

    # Convert date columns once, inside the cached function.
    date_columns = {
        "attendance": ("Attendance_Date",),
        "overtime": ("Attendance_Date",),
        "leave": ("Start_Date", "End_Date"),
        "employees": ("Joining_Date",),
    }
    for table, columns in date_columns.items():
        frame = data.get(table)
        if frame is not None:
            for column in columns:
                if column in frame.columns:
                    frame[column] = pd.to_datetime(frame[column], errors="coerce")

    # Normalize employee IDs once. This avoids repeated astype(str) conversions
    # across every filter interaction and dashboard rerun.
    for table in ("employees", "attendance", "leave", "overtime"):
        frame = data.get(table)
        if frame is not None and "Employee_ID" in frame.columns:
            frame["_Employee_ID_Key"] = frame["Employee_ID"].astype("string").str.strip()
    return data


def refresh_data():
    get_data.clear()
    api_get_delete_history.clear()


@st.cache_data(ttl=3600)
def get_home_video_base64(video_file):
    """Cache the home background video encoding between Streamlit reruns."""
    path = Path(video_file)
    if not path.exists():
        return None
    return base64.b64encode(path.read_bytes()).decode("utf-8")


@st.cache_data(ttl=3600)
def get_logo_base64(logo_file):
    """Read and encode the logo once instead of on every Streamlit rerun."""
    path = Path(logo_file)
    if not path.exists():
        return None
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def make_json_safe(value):
    """Convert dates and pandas/numpy values into JSON-serializable values."""
    if value is None:
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, np.generic):
        value = value.item()
    if pd.isna(value):
        return None
    if isinstance(value, dict):
        return {str(key): make_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]
    return value


def api_add_employee(employee_data):
    payload = make_json_safe(employee_data)
    return api_request("POST", "/add-employee", json=payload)


def api_update_employee(employee_id, employee_data):
    payload = make_json_safe(employee_data)
    return api_request(
        "PUT", f"/update-employee/{employee_id}", json=payload
    )


def api_delete_employee(employee_id):
    return api_request("DELETE", f"/delete-employee/{employee_id}")


@st.cache_data(ttl=120)
def api_get_delete_history():
    payload = api_request("GET", "/employee-delete-history")
    return pd.DataFrame(payload.get("data", []))


try:
    data = get_data()
    employees = data["employees"]
    attendance = data["attendance"]
    leave = data["leave"]
    overtime = data["overtime"]
    departments = data["departments"]
except Exception as error:
    st.error(f"Unable to load dashboard data from FastAPI: {error}")
    st.info(
        "Make sure MySQL is running and start FastAPI in a separate terminal "
        "using: uvicorn main:app --reload"
    )
    st.stop()


# =====================================================
# COMMON FUNCTIONS
# =====================================================

def header(title, subtitle):
    st.markdown(f'<div class="main-header">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{subtitle}</div>', unsafe_allow_html=True)


def no_data(df, message="No records match the selected filters."):
    if df.empty:
        st.warning(message)
        st.stop()


def show_grid(df, key, height=420):
    """Render every dashboard table with a clearly visible light-blue theme."""
    if df is None or df.empty:
        st.info("No records to display.")
        return

    display_df = df.drop(columns=["_Employee_ID_Key"], errors="ignore").copy()

    gb = GridOptionsBuilder.from_dataframe(display_df)
    gb.configure_default_column(
        sortable=True,
        filter=True,
        floatingFilter=False,
        resizable=True,
        minWidth=130,
        wrapHeaderText=True,
        autoHeaderHeight=True,
    )
    gb.configure_grid_options(
        pagination=True,
        paginationPageSize=25,
        paginationPageSizeSelector=[25, 50, 100],
        animateRows=False,
        enableCellTextSelection=True,
        ensureDomOrder=True,
        suppressRowClickSelection=True,
        rowHeight=42,
        headerHeight=46,
    )

    # Keep selectors unprefixed: Streamlit-AgGrid injects these rules inside
    # the grid iframe, where the theme wrapper prefix can prevent matching.
    grid_css = {
        ".ag-root-wrapper": {
            "border": "1px solid #8DB7D9 !important",
            "border-radius": "10px !important",
            "overflow": "hidden !important",
            "background-color": "#EAF4FF !important",
        },
        ".ag-header": {
            "background-color": "#B9D8F2 !important",
            "color": "#173A59 !important",
            "border-bottom": "2px solid #8DB7D9 !important",
        },
        ".ag-header-cell": {
            "background-color": "#B9D8F2 !important",
            "color": "#173A59 !important",
            "font-weight": "700 !important",
            "border-right": "1px solid #A8C8E4 !important",
        },
        ".ag-header-cell-text": {
            "color": "#173A59 !important",
            "font-weight": "700 !important",
        },
        ".ag-body-viewport": {
            "background-color": "#EAF4FF !important",
        },
        ".ag-center-cols-container .ag-row": {
            "background-color": "#EAF4FF !important",
            "color": "#18324A !important",
            "border-bottom": "1px solid #D0E2F3 !important",
        },
        ".ag-center-cols-container .ag-row-odd": {
            "background-color": "#DCEBFA !important",
        },
        ".ag-center-cols-container .ag-row-hover": {
            "background-color": "#C7E0F7 !important",
        },
        ".ag-cell": {
            "color": "#18324A !important",
            "border-right": "1px solid #D0E2F3 !important",
        },
        ".ag-cell-value": {
            "color": "#18324A !important",
        },
        ".ag-paging-panel": {
            "background-color": "#D3E6F8 !important",
            "color": "#18324A !important",
            "border-top": "1px solid #A8C5DF !important",
        },
        ".ag-paging-panel *": {
            "color": "#18324A !important",
        },
        ".ag-icon": {
            "color": "#285A82 !important",
        },
        ".ag-input-field-input": {
            "background-color": "#F7FBFF !important",
            "color": "#18324A !important",
        },
    }

    AgGrid(
        display_df,
        gridOptions=gb.build(),
        height=height,
        theme="alpine",
        custom_css=grid_css,
        fit_columns_on_grid_load=True,
        allow_unsafe_jscode=False,
        key=key,
    )


def safe_date(value):
    if pd.isna(value):
        return None
    return pd.to_datetime(value).date()


def safe_value(value):
    if value is None:
        return None
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    if isinstance(value, np.generic):
        return value.item()
    return value


def save_employee_update(selected_id, updated_data):
    try:
        if not updated_data:
            return False, "There are no editable fields to update."
        api_update_employee(selected_id, updated_data)
        return True, "Employee updated successfully!"
    except Exception as error:
        return False, str(error)


def employee_form_columns(df):
    # Internal helper columns must never appear in Add/Edit Employee forms.
    excluded_columns = {"Department_Name", "Manager_Name", "Location", "_Employee_ID_Key"}
    return [column for column in df.columns if column not in excluded_columns]


def make_employee_input(column, current_value=None, mode="add"):
    key = f"{mode}_{column}"

    if "date" in column.lower():
        value = safe_date(current_value) if current_value is not None else None
        return st.date_input(column, value=value, key=key)

    if current_value is not None and isinstance(current_value, (bool, np.bool_)):
        return st.checkbox(column, value=bool(current_value), key=key)

    if current_value is not None and isinstance(current_value, (int, np.integer)):
        return st.number_input(column, value=int(current_value), step=1, key=key)

    if current_value is not None and isinstance(current_value, (float, np.floating)):
        return st.number_input(column, value=float(current_value), step=0.1, key=key)

    if current_value is None or pd.isna(current_value):
        current_text = ""
    else:
        current_text = str(current_value)

    return st.text_input(
        column,
        value=current_text,
        placeholder=f"Enter {column}",
        key=key,
    )


# =====================================================
# SIDEBAR LOGO AND NAVIGATION
# =====================================================

logo_path = Path(__file__).parent / "assets" / "logo.png"
logo_base64 = get_logo_base64(str(logo_path))
if logo_base64:
    st.sidebar.markdown(
        f"""
        <div style="display:flex;justify-content:center;align-items:center;padding:10px 0 15px;">
            <img src="data:image/png;base64,{logo_base64}"
                 style="width:190px;max-width:100%;height:auto;">
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.title(" Workforce Analytics")
st.sidebar.caption("Employee Attendance, Leave & Utilization")

page_icons = {
    "Home": "🏠",
    "Employee Management": "🧑‍💼",
    "Attendance Analysis": "📅",
    "Leave Analysis": "🏖️",
    "Absenteeism Analysis": "⚠️",
    "Overtime Analysis": "⏰",
    "Workforce Utilization": "👥",
    "Data Explorer": "🗂️",

}

page = st.sidebar.radio(
    "Select Dashboard",
    list(page_icons.keys()),
    format_func=lambda item: f"{page_icons[item]}  {item}",
)

st.sidebar.divider()
st.sidebar.caption("Dataset period: Jan 2025 – Dec 2026")
st.sidebar.caption(f"Employees: {employees['Employee_ID'].nunique():,}")


# =====================================================
# SHARED FILTERS
# =====================================================

st.sidebar.subheader("Filters")

if attendance.empty:
    st.error("No attendance records are available in the database.")
    st.stop()

attendance = attendance.loc[attendance["Attendance_Date"].notna()]

if attendance.empty:
    st.error("Attendance dates are missing or invalid.")
    st.stop()

min_date = attendance["Attendance_Date"].min().date()
max_date = attendance["Attendance_Date"].max().date()

date_range = st.sidebar.date_input(
    "Attendance date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

dept_options = sorted(
    departments["Department_Name"].dropna().astype(str).unique().tolist()
)
selected_dept = st.sidebar.selectbox(
    "🏢 Department",
    ["All Departments"] + dept_options,
    key="department_filter",
)
 
# GENDER FILTER
gender_options = sorted(
    employees["Gender"].dropna().astype(str).unique().tolist()
)

selected_gender = st.sidebar.selectbox(
    "👤 Gender",
    ["All Genders"] + gender_options,
    key="gender_filter",
)

status_options = sorted(
    attendance["Attendance_Status"].dropna().astype(str).unique().tolist()
)
selected_status = st.sidebar.selectbox(
    "📅 Attendance Status",
    ["All Status"] + status_options,
    key="attendance_status_filter",
)

# ==========================================
# APPLY DEPARTMENT AND GENDER FILTERS
# ==========================================

filtered_emp = employees.copy()

# Department filter
if selected_dept != "All Departments":
    filtered_emp = filtered_emp[
        filtered_emp["Department_Name"].astype(str) == selected_dept
    ].copy()

# Gender filter
if selected_gender != "All Genders":
    filtered_emp = filtered_emp[
        filtered_emp["Gender"].astype(str) == selected_gender
    ].copy()

# GLOBAL INDIVIDUAL EMPLOYEE FILTER
# Employee choices respect the active department and gender filters.
employee_filter_options = ["All Employees"]
employee_filter_map = {"All Employees": None}

for _, employee_row in filtered_emp.iterrows():
    employee_id = str(employee_row["Employee_ID"]).strip()
    employee_name = str(employee_row.get("Employee_Name", ""))
    if employee_name.lower() == "nan":
        employee_name = "Unnamed"
    employee_filter_label = f"{employee_id} - {employee_name}"
    if employee_filter_label not in employee_filter_map:
        employee_filter_options.append(employee_filter_label)
        employee_filter_map[employee_filter_label] = employee_id

selected_employee_label = st.sidebar.selectbox(
    "👤 Individual Employee",
    employee_filter_options,
    key="global_employee_filter",
)
selected_employee_id = employee_filter_map[selected_employee_label]



employee_ids_for_filter = set(
    filtered_emp["_Employee_ID_Key"].dropna().astype(str).tolist()
)

# Apply the global employee selection after department and gender filters.
if selected_employee_id is not None:
    employee_ids_for_filter.intersection_update({str(selected_employee_id).strip()})

date_start = pd.Timestamp(start_date)
date_end_exclusive = pd.Timestamp(end_date) + pd.Timedelta(days=1)

filtered_att = attendance[
    (attendance["Attendance_Date"] >= date_start)
    & (attendance["Attendance_Date"] < date_end_exclusive)
    & attendance["_Employee_ID_Key"].isin(employee_ids_for_filter)
].copy()

# Keep an unfiltered-by-status copy for accurate attendance-rate comparisons.
filtered_att_all_status = filtered_att.copy()

if selected_status != "All Status":
    filtered_att = filtered_att[
        filtered_att["Attendance_Status"] == selected_status
    ].copy()

leave_mask = (
    (leave["End_Date"] >= date_start)
    & (leave["Start_Date"] < date_end_exclusive)
)
filtered_leave = leave[
    leave["_Employee_ID_Key"].isin(employee_ids_for_filter)
    & leave_mask.fillna(False)
].copy()

filtered_ot = overtime[
    overtime["_Employee_ID_Key"].isin(employee_ids_for_filter)
    & (overtime["Attendance_Date"] >= date_start)
    & (overtime["Attendance_Date"] < date_end_exclusive)
].copy()


# =====================================================
# HOME PAGE
# =====================================================


if page == "Home":

    # ==========================================
    # VIDEO BACKGROUND
    # ==========================================

    video_path = Path(__file__).parent / "assets" / "home_background.mp4"

    video_base64 = get_home_video_base64(str(video_path))

    if video_base64:
        st.markdown(
            f"""
<style>
#home-background-video {{
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    object-fit: cover;
    z-index: 0;
    opacity: 0.12;
    pointer-events: none;
}}

[data-testid="stMain"] {{
    position: relative;
    z-index: 1;
    background: transparent !important;
}}
</style>

<video id="home-background-video" autoplay muted loop playsinline>
    <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
</video>
            """,
            unsafe_allow_html=True,
        )

    # ==========================================
    # COMPANY HERO SECTION
    # ==========================================

    company_logo_path = Path(__file__).parent / "assets" / "logo.png"

    # Display the company logo using Streamlit's native image component.
    # This avoids exposing Base64 image data as visible text in the browser.
    if company_logo_path.exists():
        logo_left, logo_center, logo_right = st.columns([1, 1, 1])
        with logo_center:
            st.image(str(company_logo_path), width=210)
    else:
        st.warning(
            "Company logo was not found. Place company.png inside the assets folder."
        )

    st.markdown(
        """
        <div class="home-hero">
            <div class="home-hero-title">
                Welcome to NexaGate Solutions
            </div>
            <div class="home-hero-subtitle">
                Technology • Innovation • Growth
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ==========================================
    # ABOUT OUR COMPANY
    # ==========================================

    st.markdown("## About NexaGate Solutions")

    st.markdown(
        """
<div class="home-description">
    NexaGate Solutions is a technology-focused organization committed
    to helping businesses embrace digital innovation. We believe in
    using technology, creative thinking and practical solutions to
    address business challenges and support continuous development.
    Our focus is on quality, collaboration, customer satisfaction
    and building long-term relationships.
</div>
        """,
        unsafe_allow_html=True,
    )

    # ==========================================
    # VISION AND MISSION
    # ==========================================

    st.markdown("## Our Vision & Mission")

    vision_col, mission_col = st.columns(2)

    with vision_col:
        st.markdown(
            """
<div class="objective-card">
    <div class="objective-title">🌟 Our Vision</div>
    <div class="objective-description">
        To create a future where technology and innovation empower
        businesses, simplify challenges and open new opportunities
        for growth.
    </div>
</div>
            """,
            unsafe_allow_html=True,
        )

    with mission_col:
        st.markdown(
            """
<div class="objective-card">
    <div class="objective-title">🎯 Our Mission</div>
    <div class="objective-description">
        To deliver meaningful technology solutions through innovation,
        quality, teamwork and a strong commitment to customer satisfaction.
    </div>
</div>
            """,
            unsafe_allow_html=True,
        )

    # ==========================================
    # CORE VALUES
    # ==========================================

    st.markdown("## Our Core Values")

    company_values = [
        (
            "💡 Innovation",
            "Encouraging creative ideas and embracing new possibilities."
        ),
        (
            "🤝 Integrity",
            "Building trust through honesty and transparency."
        ),
        (
            "⭐ Excellence",
            "Maintaining quality and striving for continuous improvement."
        ),
        (
            "👥 Teamwork",
            "Working together to achieve shared goals."
        ),
        (
            "🎯 Customer Focus",
            "Understanding customer needs and delivering meaningful value."
        ),
        (
            "🚀 Growth",
            "Learning continuously and adapting to a changing world."
        ),
    ]

    for row_start in range(0, len(company_values), 2):

        columns = st.columns(2)

        for offset, (title, description) in enumerate(
            company_values[row_start:row_start + 2]
        ):

            with columns[offset]:

                st.markdown(
                    f"""
<div class="objective-card">
    <div class="objective-title">{title}</div>
    <div class="objective-description">{description}</div>
</div>
                    """,
                    unsafe_allow_html=True,
                )

    # ==========================================
    # AREAS OF EXPERTISE
    # ==========================================

    st.markdown("## Our Areas of Expertise")

    expertise = [
        (
            "💻 Technology Solutions",
            "Using technology to address business needs and challenges."
        ),
        (
            "📊 Data & Insights",
            "Supporting informed decisions through meaningful information."
        ),
        (
            "🌐 Digital Innovation",
            "Exploring digital approaches to improve business processes."
        ),
        (
            "⚙️ Business Development",
            "Encouraging efficiency, improvement and sustainable growth."
        ),
    ]

    for row_start in range(0, len(expertise), 2):

        columns = st.columns(2)

        for offset, (title, description) in enumerate(
            expertise[row_start:row_start + 2]
        ):

            with columns[offset]:

                st.markdown(
                    f"""
<div class="objective-card">
    <div class="objective-title">{title}</div>
    <div class="objective-description">{description}</div>
</div>
                    """,
                    unsafe_allow_html=True,
                )

    # ==========================================
    # COMPANY FOOTER
    # ==========================================

    st.markdown(
        """
<div class="home-hero">
    <div class="home-hero-title">NexaGate Solutions</div>
    <div class="home-hero-subtitle">
        Inspiring Innovation. Empowering Growth.
    </div>
</div>
        """,
        unsafe_allow_html=True,
    )

# =====================================================
# EMPLOYEE MANAGEMENT
# =====================================================

elif page == "Employee Management":
    header(
        "Employee Management",
        "Add, edit and delete employee information.",
    )

    # Executive summary KPI cards are displayed here only.
    kpis = calculate_kpis(filtered_att, filtered_leave, filtered_ot, filtered_emp)
    st.markdown("## Workforce Overview")
    total_departments = filtered_emp["Department_Name"].nunique()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Employees", f"{kpis['employees']:,}")
    c2.metric("Total Departments", f"{total_departments:,}")
    c3.metric("Attendance rate", f"{kpis['attendance_rate']:.1f}%")
    c4.metric("Absenteeism rate", f"{kpis['absenteeism_rate']:.1f}%")
    c5.metric("Overtime hours", f"{kpis['overtime_hours']:,.0f}")

    st.divider()

    action = st.selectbox(
        "Select Action",
        ["Add Employee", "Edit Employee", "Delete Employee"],
        key="employee_management_action",
    )

    # ADD EMPLOYEE
    if action == "Add Employee":
        st.markdown("## ➕ New Employee Registration")
        employee_columns = employee_form_columns(employees)
        department_options = (
            departments[["Department_ID", "Department_Name"]]
            .drop_duplicates().dropna().reset_index(drop=True)
        )

        with st.form("add_employee_form"):
            st.write("### Employee Personal & Professional Details")
            new_employee = {}

            for column in employee_columns:
                if column == "Department_ID":
                    if department_options.empty:
                        st.warning("No departments are available.")
                        new_employee[column] = None
                    else:
                        selected_department = st.selectbox(
                            "🏢 Department",
                            department_options["Department_Name"].tolist(),
                            key="add_department",
                        )
                        new_employee[column] = department_options.loc[
                            department_options["Department_Name"] == selected_department,
                            "Department_ID",
                        ].iloc[0]
                else:
                    new_employee[column] = make_employee_input(
                        column, current_value=None, mode="add"
                    )

            submitted = st.form_submit_button("➕ Add Employee")

        if submitted:
            required_fields = [
                col for col in ("Employee_ID", "Employee_Name")
                if col in new_employee
            ]
            missing = [
                col for col in required_fields
                if new_employee.get(col) is None
                or str(new_employee.get(col)).strip() == ""
            ]

            if missing:
                st.error("Please enter: " + ", ".join(missing))
            elif (
                "Department_ID" in new_employee
                and new_employee["Department_ID"] is None
            ):
                st.error("Please select a department.")
            else:
                try:
                    api_add_employee(new_employee)
                    refresh_data()
                    st.success("New employee added successfully!")
                    st.rerun()
                except Exception as error:
                    st.error(f"Unable to add employee: {error}")

    # EDIT EMPLOYEE
    elif action == "Edit Employee":
        st.markdown("## ✏️ Employee Information")
        employee_ids = sorted(
            employees["Employee_ID"].dropna().astype(str).unique().tolist()
        )

        if not employee_ids:
            st.warning("No employee records are available to edit.")
        else:
            selected_id = st.selectbox(
                "Select Employee ID", employee_ids, key="edit_employee_id"
            )
            selected_employee = employees[
                employees["Employee_ID"].astype(str) == selected_id
            ]

            if not selected_employee.empty:
                employee_row = selected_employee.iloc[0]
                editable_columns = employee_form_columns(employees)
                department_options = (
                    departments[["Department_ID", "Department_Name"]]
                    .drop_duplicates().dropna().reset_index(drop=True)
                )

                with st.form("edit_employee_form"):
                    st.write("### Update Employee Details")
                    updated_data = {}

                    for column in editable_columns:
                        current_value = employee_row[column]

                        if column == "Employee_ID":
                            st.text_input(
                                column, value=str(current_value), disabled=True
                            )
                            continue

                        if column == "Department_ID":
                            if department_options.empty:
                                st.warning("No departments are available.")
                                continue

                            current_department = department_options.loc[
                                department_options["Department_ID"] == current_value,
                                "Department_Name",
                            ]
                            current_name = (
                                current_department.iloc[0]
                                if not current_department.empty
                                else department_options["Department_Name"].iloc[0]
                            )
                            names = department_options["Department_Name"].tolist()
                            index = names.index(current_name) if current_name in names else 0
                            selected_department = st.selectbox(
                                "🏢 Department",
                                names,
                                index=index,
                                key=f"edit_{selected_id}_department",
                            )
                            updated_data[column] = department_options.loc[
                                department_options["Department_Name"] == selected_department,
                                "Department_ID",
                            ].iloc[0]
                        else:
                            updated_data[column] = make_employee_input(
                                column,
                                current_value=current_value,
                                mode=f"edit_{selected_id}",
                            )

                    save = st.form_submit_button("💾 Update Employee")

                if save:
                    success, message = save_employee_update(
                        selected_id, updated_data
                    )
                    if success:
                        st.success(message)
                        refresh_data()
                        st.rerun()
                    else:
                        st.error(f"Update failed: {message}")

    # DELETE EMPLOYEE + DELETE HISTORY
    elif action == "Delete Employee":
        st.markdown("## 🗑️ Delete Employee")
        st.caption("Delete an employee and keep a permanent audit record below.")

        # Delete-history storage and employee deletion are handled by FastAPI.

        employee_ids = sorted(
            employees["Employee_ID"].dropna().astype(str).unique().tolist()
        )

        if not employee_ids:
            st.info("There are currently no employee records available to delete.")
        else:
            selected_id = st.selectbox(
                "Select Employee ID", employee_ids, key="delete_employee_id"
            )
            selected_employee = employees[
                employees["Employee_ID"].astype(str) == selected_id
            ]

            if not selected_employee.empty:
                employee_row = selected_employee.iloc[0]
                employee_name = employee_row.get("Employee_Name", "Selected employee")
                department_id = employee_row.get("Department_ID")
                department_name = employee_row.get("Department_Name")

                st.warning(
                    f"You are about to delete {employee_name} "
                    f"(Employee ID: {selected_id})."
                )

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this employee.",
                    key=f"confirm_delete_{selected_id}",
                )

                if st.button(
                    "🗑️ Delete Employee",
                    disabled=not confirm_delete,
                    key=f"delete_button_{selected_id}",
                ):
                    try:
                        api_delete_employee(selected_id)
                        refresh_data()
                        st.success(
                            "Employee deleted successfully and added to delete history."
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(f"Delete failed: {error}")

        # DELETE HISTORY - shown on the same page, below the delete form.
        st.divider()
        st.markdown("## 📜 Employee Delete History")
        st.caption("A permanent record of employees successfully deleted from the employees table.")

        try:
            history_df = api_get_delete_history()

            if history_df.empty:
                st.info("No employee deletion history available yet. Deleted employees will appear here.")
            else:
                metric_col1, metric_col2 = st.columns(2)
                with metric_col1:
                    st.metric("Total Deleted Employees", len(history_df))
                with metric_col2:
                    st.metric("Most Recent Deletion", str(history_df.iloc[0]["Deleted_At"]))

                search_history = st.text_input(
                    "🔎 Search delete history",
                    placeholder="Search by Employee ID, name or department...",
                    key="delete_history_search",
                )

                filtered_history = history_df.copy()
                if search_history.strip():
                    search_value = search_history.strip().lower()
                    searchable_columns = [
                        column for column in
                        ["Employee_ID", "Employee_Name", "Department_Name", "Deleted_By"]
                        if column in filtered_history.columns
                    ]
                    mask = filtered_history[searchable_columns].fillna("").astype(str).apply(
                        lambda column: column.str.lower().str.contains(search_value, regex=False)
                    ).any(axis=1)
                    filtered_history = filtered_history[mask]

                st.write(f"Showing {len(filtered_history):,} of {len(history_df):,} deletion records")
                if filtered_history.empty:
                    st.warning("No deletion records match your search.")
                else:
                    show_grid(
                        filtered_history,
                        key="employee_delete_history_grid",
                        height=380,
                    )
                    st.download_button(
                        "⬇️ Download Delete History",
                        data=filtered_history.to_csv(index=False).encode("utf-8"),
                        file_name="employee_delete_history.csv",
                        mime="text/csv",
                        key="download_employee_delete_history",
                    )
        except Exception as error:
            st.error(f"Unable to load employee delete history: {error}")


# =====================================================
# ATTENDANCE ANALYSIS
# =====================================================

elif page == "Attendance Analysis":
    header(
        "Attendance Analysis",
        "Explore presence, work-from-home, half-day, late arrival and monthly patterns.",
    )
    no_data(filtered_att)

    present_like = filtered_att["Attendance_Status"].isin(
        ["Present", "Work From Home", "Half Day"]
    ).sum()
    total_records = len(filtered_att)
    participation_rate = present_like / total_records * 100 if total_records else 0
    late_avg = filtered_att.loc[
        filtered_att["Late_Minutes"] > 0, "Late_Minutes"
    ].mean()

    a, b, c = st.columns(3)
    a.metric("Attendance records", f"{total_records:,}")
    b.metric("Attendance participation", f"{participation_rate:.1f}%")
    c.metric("Average late minutes", f"{late_avg:.1f}" if pd.notna(late_avg) else "0")

    trend = monthly_attendance(filtered_att)
    if not trend.empty:
        st.subheader("Monthly attendance trend")
        fig = px.line(
            trend, x="Month",
            y=["Attendance_Rate", "Absenteeism_Rate"],
            markers=True,
            labels={"value": "Rate (%)", "variable": "Metric"},
        )
        show_chart(fig)

    left, right = st.columns(2)
    with left:
        st.subheader("Attendance status")
        status = (
            filtered_att["Attendance_Status"].value_counts()
            .rename_axis("Status").reset_index(name="Records")
        )
        fig = px.bar(status, x="Status", y="Records", color="Status")
        show_chart(fig)

    with right:
        st.subheader("Late Arrivals by Department")

        # Count only actual late-arrival records and sort from lowest to highest
        # so the highest department appears at the top of the horizontal chart.
        late = (
            filtered_att[
                filtered_att["Late_Minutes"].fillna(0) > 0
            ]
            .groupby("Department_Name")
            .size()
            .reset_index(name="Late Arrivals")
            .sort_values("Late Arrivals", ascending=True)
        )

        if not late.empty:
            fig = px.bar(
                late,
                x="Late Arrivals",
                y="Department_Name",
                orientation="h",
                color="Late Arrivals",
                color_continuous_scale=[
                    "#D6EAF8",
                    "#85C1E9",
                    "#5DADE2",
                    "#2874A6",
                    "#154360",
                ],
                text="Late Arrivals",
                title="Late Arrivals by Department",
            )


            fig.update_layout(
                yaxis=dict(
                    title="",
                    categoryorder="total ascending",
                ),
                xaxis=dict(
                    title="Number of Late Arrivals",
                    rangemode="tozero",
                ),
                coloraxis_showscale=False,
                showlegend=False,
            )

            show_chart(fig)
        else:
            st.info("No late arrivals found for the selected filters.")

    # Department-wise attendance rate (uses all statuses so the selected
    # Attendance Status filter does not distort the percentage denominator).
    st.subheader("Department-wise Attendance")
    dept_source = filtered_att_all_status.copy()
    if not dept_source.empty and "Department_Name" in dept_source.columns:
        dept_attendance = (
            dept_source.dropna(subset=["Department_Name"])
            .groupby("Department_Name", as_index=False)
            .agg(
                Total_Records=("Attendance_ID", "count"),
                Present_Days=(
                    "Attendance_Status",
                    lambda values: values.isin(
                        ["Present", "Work From Home", "Half Day"]
                    ).sum(),
                ),
                Absent_Days=(
                    "Attendance_Status",
                    lambda values: (values == "Absent").sum(),
                ),
            )
        )
        dept_attendance["Attendance_Rate"] = (
            dept_attendance["Present_Days"]
            / dept_attendance["Total_Records"].replace(0, np.nan)
            * 100
        ).fillna(0)
        dept_attendance = dept_attendance.sort_values(
            "Attendance_Rate", ascending=True
        )

        fig = px.bar(
            dept_attendance,
            x="Attendance_Rate",
            y="Department_Name",
            orientation="h",
            color_discrete_sequence=["#38BDF8"],
            text=dept_attendance["Attendance_Rate"].map(
                lambda value: f"{value:.1f}%"
            ),
            custom_data=["Total_Records", "Present_Days", "Absent_Days"],
        )
        fig.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{y}</b><br>Attendance: %{x:.1f}%"
                "<br>Total records: %{customdata[0]}"
                "<br>Present days: %{customdata[1]}"
                "<br>Absent days: %{customdata[2]}<extra></extra>"
            ),
            marker_line_width=0,
        )
        fig.update_layout(
            xaxis=dict(title="Attendance Rate (%)", range=[0, 100]),
            yaxis=dict(title="", categoryorder="total ascending"),
            coloraxis_showscale=False,
            showlegend=False,
            height=max(350, 55 * len(dept_attendance)),
        )
        show_chart(fig, key="department_wise_attendance_chart")
    else:
        st.info("No department attendance data is available for the selected filters.")

    st.subheader("Employee attendance details")
    emp_att = filtered_att.groupby(
        ["Employee_ID", "Employee_Name", "Department_Name"],
        as_index=False,
    ).agg(
        Scheduled_Days=("Attendance_ID", "count"),
        Present_Days=(
            "Attendance_Status",
            lambda values: values.isin(["Present", "Work From Home", "Half Day"]).sum(),
        ),
        Absent_Days=("Attendance_Status", lambda values: (values == "Absent").sum()),
        Late_Minutes=("Late_Minutes", "sum"),
        Working_Hours=("Working_Hours", "sum"),
    )
    emp_att["Attendance_Rate"] = (
        emp_att["Present_Days"]
        / emp_att["Scheduled_Days"].replace(0, np.nan) * 100
    ).fillna(0).round(1)
    show_grid(
        emp_att.sort_values("Attendance_Rate"),
        key="attendance_employee_grid",
        height=420,
    )


# =====================================================
# LEAVE ANALYSIS
# =====================================================

elif page == "Leave Analysis":
    header(
        "Leave Analysis",
        "Understand leave types, approval outcomes and leave trends by department.",
    )

    if filtered_leave.empty:
        st.warning("No leave records match the selected filters.")
    else:
        approved = filtered_leave[filtered_leave["Leave_Status"] == "Approved"]
        a, b, c = st.columns(3)
        a.metric("Leave requests", f"{len(filtered_leave):,}")
        b.metric("Approved requests", f"{len(approved):,}")
        c.metric("Approved leave days", f"{approved['Total_Leave_Days'].sum():,.0f}")

        left, right = st.columns(2)
        with left:
            st.subheader("Requests by leave type")
            leave_types = (
                filtered_leave["Leave_Type"].value_counts()
                .rename_axis("Leave Type").reset_index(name="Requests")
            )
            fig = px.pie(
                leave_types, names="Leave Type", values="Requests", hole=0.4
            )
            show_chart(fig)

        with right:
            st.subheader("Requests by approval status")
            leave_status = (
                filtered_leave["Leave_Status"].value_counts()
                .rename_axis("Status").reset_index(name="Requests")
            )
            fig = px.bar(
                leave_status, x="Status", y="Requests", color="Status"
            )
            show_chart(fig)

        st.subheader("Leave by Department")
        leave_department = filtered_leave.merge(
            employees[["Employee_ID", "Department_ID"]],
            on="Employee_ID", how="left",
        )
        leave_department = leave_department.merge(
            departments[["Department_ID", "Department_Name"]],
            on="Department_ID", how="left",
        )
        department_leave = (
            leave_department.dropna(subset=["Department_Name"])
            .groupby("Department_Name", as_index=False)["Total_Leave_Days"]
            .sum()
        )
        if not department_leave.empty:
            fig = px.treemap(
                department_leave,
                path=["Department_Name"],
                values="Total_Leave_Days",
                color="Total_Leave_Days",
                color_continuous_scale=["#D6EAF8", "#85C1E9", "#2874A6", "#154360"],
                title="Leave Days by Department",
            )
            fig.update_traces(
                texttemplate="%{label}<br>%{value:,.0f} days<br>%{percentRoot:.1%}",
                textfont=dict(color="#000000", size=13),
                marker=dict(line=dict(color="#1B2733", width=2)),
            )
            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig)
        else:
            st.info("No department leave data is available for the selected filters.")

        st.subheader("Leave records")
        show_grid(filtered_leave, key="leave_records_grid", height=480)


# =====================================================
# ABSENTEEISM ANALYSIS
# =====================================================

elif page == "Absenteeism Analysis":
    header(
        "Absenteeism Analysis",
        "Identify absence patterns and employees or departments that may need HR attention.",
    )
    no_data(filtered_att)

    abs_df = filtered_att[
        filtered_att["Attendance_Status"] == "Absent"
    ].copy()
    absence_rate = len(abs_df) / len(filtered_att) * 100 if len(filtered_att) else 0

    a, b, c = st.columns(3)
    a.metric("Absent records", f"{len(abs_df):,}")
    b.metric("Absenteeism rate", f"{absence_rate:.2f}%")
    c.metric("Employees with absences", f"{abs_df['Employee_ID'].nunique():,}")

    trend = (
        abs_df.assign(Month=abs_df["Attendance_Date"].dt.to_period("M").astype(str))
        .groupby("Month").size().reset_index(name="Absent_Days")
    )
    if not trend.empty:
        st.subheader("Monthly absent days")
        fig = px.line(trend, x="Month", y="Absent_Days", markers=True)
        show_chart(fig)
    else:
        st.info("No absences were recorded for the selected filters.")

    department_absences = (
        abs_df.groupby("Department_Name").size()
        .reset_index(name="Absent_Days")
        .sort_values("Absent_Days", ascending=False)
    )
    st.subheader("Absences by department")
    if not department_absences.empty:
        fig = px.bar(
            department_absences, x="Department_Name", y="Absent_Days",
            color="Absent_Days",
            color_continuous_scale=["#D6EAF8", "#5DADE2", "#154360"],
            text="Absent_Days",
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(coloraxis_showscale=False, yaxis_title="Absent Days")
        show_chart(fig)


    employee_absences = filtered_att.groupby(
        ["Employee_ID", "Employee_Name", "Department_Name"],
        as_index=False,
    ).agg(
        Scheduled_Days=("Attendance_ID", "count"),
        Absent_Days=("Attendance_Status", lambda values: (values == "Absent").sum()),
    )
    employee_absences["Absenteeism_Rate"] = (
        employee_absences["Absent_Days"]
        / employee_absences["Scheduled_Days"].replace(0, np.nan) * 100
    ).fillna(0).round(2)

    st.subheader("Employees with highest absenteeism")
    show_grid(
        employee_absences.sort_values(
            ["Absenteeism_Rate", "Absent_Days"], ascending=False
        ), 
        key="absenteeism_employee_grid",
        height=420,
    )


# =====================================================
# OVERTIME ANALYSIS
# =====================================================

elif page == "Overtime Analysis":
    header(
        "Overtime Analysis",
        "Monitor overtime volume, cost and distribution across employees and departments.",
    )

    if filtered_ot.empty:
        st.warning("No overtime records match the selected filters.")
    else:
        summary = overtime_summary(filtered_ot)
        a, b, c = st.columns(3)
        a.metric("Overtime records", f"{summary['records']:,}")
        b.metric("Overtime hours", f"{summary['hours']:,.1f}")
        c.metric("Overtime cost", f"₹{summary['cost']:,.0f}")

        # Two overtime distribution pie charts side by side directly below the KPI cards.
        left, right = st.columns(2)

        with left:
            st.subheader("Male and Female Overtime")
            gender_ot = filtered_ot.merge(
                employees[["Employee_ID", "Gender"]].drop_duplicates("Employee_ID"),
                on="Employee_ID", how="left",
            )
            gender_ot["Gender"] = gender_ot["Gender"].fillna("Not specified")
            gender_summary = (
                gender_ot.groupby("Gender", as_index=False)["Overtime_Hours"].sum()
            )
            if not gender_summary.empty:
                gender_fig = px.pie(
                    gender_summary,
                    names="Gender",
                    values="Overtime_Hours",
                    hole=0.48,
                    color="Gender",
                    color_discrete_map={
                        "Male": "#A78BFA",
                        "Female": "#D8B4FE",
                        "Not specified": "#76558F",
                    },
                    title="Overtime Hours by Gender",
                )
                gender_fig.update_traces(
                    texttemplate="%{label}<br>%{value:,.1f} hrs<br>%{percent}",
                    textposition="inside",
                    textfont=dict(color="#000000", size=12),
                )
                show_chart(gender_fig)
            else:
                st.info("No gender-based overtime data is available.")

        with right:
            st.subheader("Approval status")
            approval = (
                filtered_ot["Approval_Status"].value_counts()
                .rename_axis("Status").reset_index(name="Records")
            )
            if not approval.empty:
                approval_fig = px.pie(
                    approval,
                    names="Status",
                    values="Records",
                    hole=0.4,
                    title="Overtime Approval Status",
                )
                approval_fig.update_traces(
                    texttemplate="%{label}<br>%{value:,}<br>%{percent}",
                    textposition="inside",
                    textfont=dict(color="#000000", size=12),
                )
                show_chart(approval_fig)
            else:
                st.info("No overtime approval data is available.")

        # Department chart appears below both pie charts and uses the full width.
        st.subheader("Overtime Hours by Department")
        department_ot = (
            filtered_ot.groupby("Department_Name", as_index=False)["Overtime_Hours"]
            .sum()
            .sort_values("Overtime_Hours", ascending=True)
        )
        if not department_ot.empty:
            department_fig = px.bar(
                department_ot,
                x="Overtime_Hours",
                y="Department_Name",
                orientation="h",
                color="Overtime_Hours",
                color_continuous_scale=[
                    "#E9D5FF", "#C4A1E8", "#A78BFA", "#7040A5", "#45206F"
                ],
                text="Overtime_Hours",
                title="Overtime Hours by Department",
            )
            department_fig.update_traces(
                texttemplate="%{x:,.1f}",
                textposition="outside",
                textfont=dict(color="#FFFFFF", size=12),
                cliponaxis=False,
                marker_line_width=0,
            )
            max_ot = float(department_ot["Overtime_Hours"].max())
            department_fig.update_layout(
                yaxis=dict(title="", categoryorder="total ascending"),
                xaxis=dict(
                    title="Overtime Hours",
                    rangemode="tozero",
                    range=[0, max_ot * 1.18 if max_ot > 0 else 1],
                    tickformat=",.1f",
                ),
                coloraxis_showscale=False,
                showlegend=False,
                margin=dict(r=75),
            )
            show_chart(department_fig)
        else:
            st.info("No department overtime data is available.")

        st.subheader("Employees with highest overtime")
        employee_ot = filtered_ot.groupby(
            ["Employee_ID", "Employee_Name", "Department_Name"],
            as_index=False,
        ).agg(
            Overtime_Hours=("Overtime_Hours", "sum"),
            Overtime_Cost_INR=("Overtime_Cost_INR", "sum"),
        )
        show_grid(
            employee_ot.sort_values("Overtime_Hours", ascending=False),
            key="overtime_employee_grid",
            height=420,
        )


# =====================================================
# WORKFORCE UTILIZATION
# =====================================================

elif page == "Workforce Utilization":
    header(
        "Workforce Utilization",
        "Compare productive hours with scheduled hours to understand workforce capacity usage.",
    )
    no_data(filtered_att)

    utilization = utilization_summary(filtered_att)
    total_scheduled = filtered_att["Scheduled_Hours"].sum()
    total_productive = filtered_att["Productive_Hours"].sum()
    overall_utilization = (
        total_productive / total_scheduled * 100 if total_scheduled > 0 else 0
    )

    a, b, c = st.columns(3)
    a.metric("Scheduled hours", f"{total_scheduled:,.0f}")
    b.metric("Productive hours", f"{total_productive:,.0f}")
    c.metric("Workforce utilization", f"{overall_utilization:.1f}%")

    st.caption(
        "Utilization = total productive hours ÷ total scheduled hours × 100."
    )

    department_utilization = filtered_att.groupby(
        "Department_Name", as_index=False
    ).agg(
        Scheduled_Hours=("Scheduled_Hours", "sum"),
        Productive_Hours=("Productive_Hours", "sum"),
    )
    department_utilization["Utilization_Rate"] = (
        department_utilization["Productive_Hours"]
        / department_utilization["Scheduled_Hours"].replace(0, np.nan) * 100
    ).fillna(0).round(2)

    # =====================================================
    # DEPARTMENT-WISE SCHEDULED VS PRODUCTIVE HOURS
    # =====================================================
    st.subheader("Department-wise Scheduled vs Productive Hours")

    department_hours = filtered_att.groupby(
        "Department_Name", as_index=False
    ).agg(
        Scheduled_Hours=("Scheduled_Hours", "sum"),
        Productive_Hours=("Productive_Hours", "sum"),
    )

    department_hours = department_hours.sort_values(
        "Scheduled_Hours", ascending=False
    )

    if not department_hours.empty:
        department_hours_long = department_hours.melt(
            id_vars="Department_Name",
            value_vars=["Scheduled_Hours", "Productive_Hours"],
            var_name="Hour_Type",
            value_name="Hours",
        )

        department_hours_long["Hour_Type"] = department_hours_long[
            "Hour_Type"
        ].replace({
            "Scheduled_Hours": "Scheduled Hours",
            "Productive_Hours": "Productive Hours",
        })

        fig = px.bar(
            department_hours_long,
            x="Department_Name",
            y="Hours",
            color="Hour_Type",
            barmode="group",
            text="Hours",
            color_discrete_map={
                "Scheduled Hours": "#8B9BB4",
                "Productive Hours": "#00D4C7",
            },
            title="Scheduled Hours vs Productive Hours by Department",
        )

        fig.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
            textfont=dict(size=11, color="#FFFFFF"),
            cliponaxis=False,
        )

        max_hours = float(department_hours_long["Hours"].max())
        fig.update_layout(
            barmode="group",
            bargap=0.25,
            bargroupgap=0.12,
            xaxis_title="Department",
            yaxis_title="Hours",
            legend_title="Hour Type",
            uniformtext_minsize=9,
            uniformtext_mode="hide",
            yaxis=dict(
                rangemode="tozero",
                range=[0, max_hours * 1.18 if max_hours > 0 else 1],
            ),
            margin=dict(t=65, b=45, r=35),
        )
        show_chart(fig)
    else:
        st.info("No department-wise scheduled or productive hours are available.")

    st.subheader("Employee utilization")
    show_grid(
        utilization.sort_values("Utilization_Rate"),
        key="employee_utilization_grid",
        height=420,
    )


# =====================================================
# DATA EXPLORER
# =====================================================

elif page == "Data Explorer":
    header(
        "Data Explorer",
        "View individual employee details and explore all employee records.",
    )

    if st.button("🔄 Refresh Employee Data"):
        refresh_data()
        st.rerun()

    st.markdown("## 👤 Employee Details")
    employee_ids = sorted(
        employees["Employee_ID"].dropna().astype(str).unique().tolist()
    )

    if employee_ids:
        selected_id = st.selectbox(
            "Select Employee ID", employee_ids, key="explorer_employee_id"
        )
        # Normalize IDs before matching so whitespace or mixed data types do not
        # cause the wrong employee row to be displayed.
        selected_employee = employees.loc[
            employees["_Employee_ID_Key"] == str(selected_id).strip()
        ].drop(columns=["_Employee_ID_Key"], errors="ignore").copy()

        if not selected_employee.empty:
            # One employee record, displayed as readable label/value pairs.
            # Keep every column returned by the employee data source.
            employee_row = selected_employee.iloc[0]

            with st.container(border=True):
                employee_fields = list(employee_row.items())
                for start in range(0, len(employee_fields), 2):
                    left, right = st.columns(2)

                    field_name, field_value = employee_fields[start]
                    display_name = str(field_name).replace("_", " ").strip()
                    if pd.isna(field_value) or str(field_value).strip() == "":
                        display_value = "N/A"
                    else:
                        display_value = str(field_value)

                    with left:
                        st.markdown(f"**{display_name}**")
                        st.write(display_value)

                    if start + 1 < len(employee_fields):
                        field_name, field_value = employee_fields[start + 1]
                        display_name = str(field_name).replace("_", " ").strip()
                        if pd.isna(field_value) or str(field_value).strip() == "":
                            display_value = "N/A"
                        else:
                            display_value = str(field_value)

                        with right:
                            st.markdown(f"**{display_name}**")
                            st.write(display_value)

            st.subheader("📅 Attendance Details")
            employee_attendance = attendance.loc[
                attendance["_Employee_ID_Key"] == str(selected_id).strip()
            ]
            st.write(f"Total attendance records: {len(employee_attendance):,}")
            show_grid(
                employee_attendance,
                key="employee_attendance_details_grid",
                height=380,
            )

            st.subheader("🏖️ Leave Details")
            employee_leave = leave.loc[
                leave["_Employee_ID_Key"] == str(selected_id).strip()
            ]
            st.write(f"Total leave records: {len(employee_leave):,}")
            if employee_leave.empty:
                st.info("No leave records found for this employee.")
            else:
                show_grid(
                    employee_leave,
                    key="employee_leave_details_grid",
                    height=350,
                )

            st.subheader("⏰ Overtime Details")
            employee_overtime = overtime.loc[
                overtime["_Employee_ID_Key"] == str(selected_id).strip()
            ]
            st.write(f"Total overtime records: {len(employee_overtime):,}")
            if employee_overtime.empty:
                st.info("No overtime records found for this employee.")
            else:
                show_grid(
                    employee_overtime,
                    key="employee_overtime_details_grid",
                    height=350,
                )

            # =====================================================
            # INDIVIDUAL EMPLOYEE PERFORMANCE CHARTS
            # =====================================================
            st.divider()
            st.subheader("📊 Individual Employee Performance")

            # Attendance KPIs and monthly attendance trend
            if not employee_attendance.empty:
                attendance_total = len(employee_attendance)
                present_total = employee_attendance[
                    "Attendance_Status"
                ].isin(["Present", "Work From Home", "Half Day"]).sum()
                absent_total = (
                    employee_attendance["Attendance_Status"] == "Absent"
                ).sum()
                attendance_rate = (
                    present_total / attendance_total * 100
                    if attendance_total else 0
                )

                k1, k2, k3 = st.columns(3)
                k1.metric("Attendance Rate", f"{attendance_rate:.1f}%")
                k2.metric("Present / WFH / Half Days", f"{present_total:,}")
                k3.metric("Absent Days", f"{absent_total:,}")

                attendance_monthly = employee_attendance.copy()
                attendance_monthly["Month"] = (
                    attendance_monthly["Attendance_Date"]
                    .dt.to_period("M").astype(str)
                )
                attendance_monthly["Present_Day"] = attendance_monthly[
                    "Attendance_Status"
                ].isin(["Present", "Work From Home", "Half Day"]).astype(int)
                attendance_monthly["Absent_Day"] = (
                    attendance_monthly["Attendance_Status"] == "Absent"
                ).astype(int)
                attendance_monthly = (
                    attendance_monthly.groupby("Month", as_index=False)
                    .agg(
                        Attendance_Records=("Attendance_ID", "count"),
                        Present_Days=("Present_Day", "sum"),
                        Absent_Days=("Absent_Day", "sum"),
                        Late_Minutes=("Late_Minutes", "sum"),
                    )
                )
                attendance_monthly["Attendance_Rate"] = (
                    attendance_monthly["Present_Days"]
                    / attendance_monthly["Attendance_Records"].replace(0, np.nan)
                    * 100
                ).fillna(0)

                left, right = st.columns(2)
                with left:
                    st.markdown("**Monthly Attendance Rate**")
                    attendance_fig = px.line(
                        attendance_monthly,
                        x="Month",
                        y="Attendance_Rate",
                        markers=True,
                        range_y=[0, 100],
                        color_discrete_sequence=["#00D4C7"],
                    )
                    show_chart(attendance_fig)
                with right:
                    st.markdown("**Monthly Present vs Absent Days**")
                    attendance_counts = attendance_monthly.melt(
                        id_vars="Month",
                        value_vars=["Present_Days", "Absent_Days"],
                        var_name="Day_Type",
                        value_name="Days",
                    )
                    attendance_counts["Day_Type"] = attendance_counts[
                        "Day_Type"
                    ].replace({
                        "Present_Days": "Present Days",
                        "Absent_Days": "Absent Days",
                    })
                    attendance_count_fig = px.bar(
                        attendance_counts,
                        x="Month",
                        y="Days",
                        color="Day_Type",
                        barmode="group",
                        color_discrete_map={
                            "Present Days": "#00D4C7",
                            "Absent Days": "#FB7185",
                        },
                    )
                    show_chart(attendance_count_fig)

                late_monthly = attendance_monthly[
                    attendance_monthly["Late_Minutes"] > 0
                ]
                if not late_monthly.empty:
                    st.markdown("**Monthly Late Minutes**")
                    late_fig = px.bar(
                        late_monthly,
                        x="Month",
                        y="Late_Minutes",
                        color_discrete_sequence=["#38BDF8"],
                    )
                    show_chart(late_fig)
            else:
                st.info("No attendance chart data is available for this employee.")

            # Leave charts
            if not employee_leave.empty:
                left, right = st.columns(2)
                with left:
                    st.markdown("**Leave Requests by Type**")
                    employee_leave_type = (
                        employee_leave["Leave_Type"].value_counts()
                        .rename_axis("Leave_Type")
                        .reset_index(name="Requests")
                    )
                    leave_type_fig = px.pie(
                        employee_leave_type,
                        names="Leave_Type",
                        values="Requests",
                        hole=0.45,
                        color_discrete_sequence=["#A78BFA", "#38BDF8", "#FBBF24", "#34D399"],
                    )
                    show_chart(leave_type_fig)
                with right:
                    st.markdown("**Leave Requests by Status**")
                    employee_leave_status = (
                        employee_leave["Leave_Status"].value_counts()
                        .rename_axis("Leave_Status")
                        .reset_index(name="Requests")
                    )
                    leave_status_fig = px.bar(
                        employee_leave_status,
                        x="Leave_Status",
                        y="Requests",
                        color_discrete_sequence=["#A78BFA"],
                    )
                    show_chart(leave_status_fig)
            else:
                st.info("No leave chart data is available for this employee.")

            # Overtime charts
            if not employee_overtime.empty:
                employee_overtime_monthly = employee_overtime.copy()
                employee_overtime_monthly["Month"] = (
                    employee_overtime_monthly["Attendance_Date"]
                    .dt.to_period("M").astype(str)
                )
                overtime_monthly = (
                    employee_overtime_monthly.groupby("Month", as_index=False)
                    .agg(
                        Overtime_Hours=("Overtime_Hours", "sum"),
                        Overtime_Cost_INR=("Overtime_Cost_INR", "sum"),
                    )
                )
                left, right = st.columns(2)
                with left:
                    st.markdown("**Monthly Overtime Hours**")
                    overtime_hours_fig = px.bar(
                        overtime_monthly,
                        x="Month",
                        y="Overtime_Hours",
                        color_discrete_sequence=["#A78BFA"],
                    )
                    show_chart(overtime_hours_fig)
                with right:
                    st.markdown("**Monthly Overtime Cost**")
                    overtime_cost_fig = px.line(
                        overtime_monthly,
                        x="Month",
                        y="Overtime_Cost_INR",
                        markers=True,
                        color_discrete_sequence=["#FBBF24"],
                    )
                    show_chart(overtime_cost_fig)

                if "Approval_Status" in employee_overtime.columns:
                    approval_counts = (
                        employee_overtime["Approval_Status"].value_counts()
                        .rename_axis("Approval_Status")
                        .reset_index(name="Records")
                    )
                    st.markdown("**Overtime Approval Status**")
                    approval_fig = px.pie(
                        approval_counts,
                        names="Approval_Status",
                        values="Records",
                        hole=0.45,
                    )
                    show_chart(approval_fig)
            else:
                st.info("No overtime chart data is available for this employee.")

            # Workforce utilization chart
            if (
                not employee_attendance.empty
                and {"Scheduled_Hours", "Productive_Hours"}.issubset(
                    employee_attendance.columns
                )
            ):
                employee_util_monthly = employee_attendance.copy()
                employee_util_monthly["Month"] = (
                    employee_util_monthly["Attendance_Date"]
                    .dt.to_period("M").astype(str)
                )
                employee_util_monthly = (
                    employee_util_monthly.groupby("Month", as_index=False)
                    .agg(
                        Scheduled_Hours=("Scheduled_Hours", "sum"),
                        Productive_Hours=("Productive_Hours", "sum"),
                    )
                )
                employee_util_monthly["Utilization_Rate"] = (
                    employee_util_monthly["Productive_Hours"]
                    / employee_util_monthly["Scheduled_Hours"].replace(0, np.nan)
                    * 100
                ).fillna(0)
                st.markdown("**Monthly Scheduled vs Productive Hours**")
                utilization_long = employee_util_monthly.melt(
                    id_vars="Month",
                    value_vars=["Scheduled_Hours", "Productive_Hours"],
                    var_name="Hour_Type",
                    value_name="Hours",
                )
                utilization_fig = px.bar(
                    utilization_long,
                    x="Month",
                    y="Hours",
                    color="Hour_Type",
                    barmode="group",
                    color_discrete_map={
                        "Scheduled_Hours": "#38BDF8",
                        "Productive_Hours": "#00D4C7",
                    },
                )
                show_chart(utilization_fig)
                st.metric(
                    "Overall Employee Utilization",
                    f"{employee_util_monthly['Productive_Hours'].sum() / employee_util_monthly['Scheduled_Hours'].sum() * 100:.1f}%"
                    if employee_util_monthly["Scheduled_Hours"].sum() > 0
                    else "0.0%",
                )
    else:
        st.warning("No employees found.")

    st.divider()
    st.markdown("## 👥 Complete Employee Table")
    st.write(f"Total Employees: {employees['Employee_ID'].nunique():,}")
    show_grid(employees, key="complete_employee_grid", height=520)

    st.download_button(
        "⬇️ Download Complete Employee Table",
        data=employees.drop(columns=["_Employee_ID_Key"], errors="ignore").to_csv(index=False).encode("utf-8"),
        file_name="complete_employee_table.csv",
        mime="text/csv",
    )

