"""PrintPlan AI — Custom CSS Theme & Dark CAD Design System.

Provides futuristic industrial dark-theme styling, glassmorphic cards,
cyan glowing accents, custom metric cards, sleek sidebar rails, and responsive layouts.
"""

import streamlit as st


def inject_custom_css():
    """Inject custom CSS rules for a high-tech dark industrial CAD workspace aesthetic."""
    css = """
    <style>
    /* Global Clean White Architectural Theme Core */
    :root {
        --bg-color: #f8fafc;
        --card-bg: #ffffff;
        --card-border: #cbd5e1;
        --accent-cyan: #0284c7;
        --accent-blue: #2563eb;
        --accent-green: #059669;
        --accent-amber: #d97706;
        --text-primary: #0f172a;
        --text-secondary: #475569;
    }

    .stApp {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }

    /* Container Spacing */
    .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }

    /* Glassmorphism Header Bar - Clean White Gradient */
    .header-banner {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }

    .header-title {
        font-size: 2.0rem;
        font-weight: 800;
        background: linear-gradient(90deg, #0284c7, #2563eb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: -0.5px;
    }

    .header-subtitle {
        color: #475569;
        font-size: 0.92rem;
        margin-top: 4px;
        margin-bottom: 0;
    }

    /* Status Badges */
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }

    .status-pill.success {
        background: #ecfdf5;
        color: #059669;
        border: 1px solid #a7f3d0;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.15);
    }

    .status-pill.info {
        background: #f0f9ff;
        color: #0284c7;
        border: 1px solid #bae6fd;
        box-shadow: 0 2px 8px rgba(2, 132, 199, 0.15);
    }

    .status-pill.warning {
        background: #fffbeb;
        color: #d97706;
        border: 1px solid #fde68a;
    }

    /* Clean White Metric Cards */
    div[data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 16px 18px !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04) !important;
    }

    div[data-testid="stMetricLabel"] {
        color: #64748b !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    div[data-testid="stMetricValue"] {
        color: #0284c7 !important;
        font-size: 1.6rem !important;
        font-weight: 800 !important;
    }

    /* Sidebar Navigation Rail & Sleek 3D CAD Menu Buttons */
    div[data-testid="stSidebar"] {
        background-color: #f1f5f9 !important;
        border-right: 1px solid #e2e8f0 !important;
    }

    /* Hide default radio circle inputs completely */
    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] input[type="radio"] {
        display: none !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label > div:first-child {
        display: none !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label {
        display: flex !important;
        align-items: center !important;
        background: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        padding: 10px 14px !important;
        margin-bottom: 8px !important;
        cursor: pointer !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        color: #334155 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04) !important;
    }

    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover {
        background: #f8fafc !important;
        border-color: #0284c7 !important;
        color: #0284c7 !important;
        transform: translateX(4px) !important;
    }

    /* Active selected CAD menu item styling */
    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label[aria-checked="true"],
    div[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(90deg, #e0f2fe 0%, #dbeafe 100%) !important;
        border: 1px solid #0284c7 !important;
        border-left: 5px solid #0284c7 !important;
        color: #0369a1 !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.15) !important;
        transform: translateX(4px) !important;
    }

    /* Inputs, Selectboxes, Steppers */
    input, select, textarea, div[data-baseweb="select"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }

    div[data-baseweb="select"] * {
        color: #0f172a !important;
    }

    /* Buttons Styling */
    .stButton > button {
        background: #ffffff;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        transition: all 0.2s ease-in-out !important;
    }

    .stButton > button:hover {
        border-color: #0284c7 !important;
        color: #0284c7 !important;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%) !important;
        border: none !important;
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(2, 132, 199, 0.3) !important;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(2, 132, 199, 0.4) !important;
    }

    /* Expanders Styling */
    .streamlit-expanderHeader {
        background-color: #ffffff !important;
        color: #0284c7 !important;
        border-radius: 8px !important;
        border: 1px solid #e2e8f0 !important;
        font-weight: 700 !important;
    }

    /* AI Copilot Cards */
    .copilot-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }

    .copilot-msg-user {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 10px;
        padding: 10px 14px;
        color: #1e3a8a;
        margin-bottom: 10px;
        font-size: 0.92rem;
    }

    .copilot-msg-ai {
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-radius: 10px;
        padding: 12px 16px;
        color: #065f46;
        margin-bottom: 12px;
        font-size: 0.92rem;
        line-height: 1.5;
    }

    .stCodeBlock {
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        background-color: #f8fafc !important;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_header(status_text: str = "Ready", status_type: str = "success"):
    """Render the glassmorphic top header bar."""
    status_class = "success" if status_type == "success" else ("warning" if status_type == "warning" else "info")
    dot = "🟢" if status_class == "success" else ("🟡" if status_class == "warning" else "🔵")

    html = f"""
    <div class="header-banner">
        <div>
            <h1 class="header-title">🏗️ AUTO2DPRINT </h1>
            <p class="header-subtitle">Vector PDF Floor Plan &rarr; Continuous 3D Concrete Printing G-Code Pipeline</p>
        </div>
        <div>
            <span class="status-pill {status_class}">{dot} {status_text}</span>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
