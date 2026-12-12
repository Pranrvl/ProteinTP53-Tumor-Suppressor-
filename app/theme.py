"""Tema Apple Smooth (Apple Native Experience + Bento Grid + Liquid Glass)
mengacu pada token desain ui-ux-pro-max-skill.
"""
import streamlit as st

APPLE_BLUE = "#0071E3"
APPLE_GREEN = "#28CD41"
APPLE_ORANGE = "#FF9F0A"
APPLE_TEXT = "#1D1D1F"
APPLE_MUTED = "#6E6E73"


def inject_apple_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --apple-bg: #F5F5F7;
            --apple-surface: rgba(255, 255, 255, 0.86);
            --apple-surface-solid: #FFFFFF;
            --apple-text: #1D1D1F;
            --apple-muted: #6E6E73;
            --apple-accent: #0071E3;
            --apple-accent-hover: #0077ED;
            --apple-border: rgba(0, 0, 0, 0.08);
            --apple-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
            --apple-shadow-hover: 0 8px 28px rgba(0, 0, 0, 0.07);
            --apple-radius: 18px;
            --apple-control-radius: 12px;
        }

        html, body, [class*="css"] {
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", system-ui, sans-serif;
            color: var(--apple-text);
            -webkit-font-smoothing: antialiased;
        }

        .stApp {
            background: radial-gradient(circle at 12% 8%, rgba(0, 113, 227, 0.05), transparent 36%),
                        radial-gradient(circle at 88% 12%, rgba(52, 199, 89, 0.04), transparent 32%),
                        var(--apple-bg);
        }

        /* Sidebar frosted glass */
        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.72);
            backdrop-filter: blur(24px) saturate(180%);
            -webkit-backdrop-filter: blur(24px) saturate(180%);
            border-right: 1px solid var(--apple-border);
        }

        /* Headings */
        h1, h2, h3 {
            color: var(--apple-text) !important;
            letter-spacing: -0.025em !important;
            font-weight: 600 !important;
        }

        /* Bento Metric Cards */
        [data-testid="stMetric"] {
            background: var(--apple-surface);
            backdrop-filter: blur(18px) saturate(160%);
            -webkit-backdrop-filter: blur(18px) saturate(160%);
            border: 1px solid var(--apple-border);
            border-radius: var(--apple-radius);
            padding: 16px 18px;
            box-shadow: var(--apple-shadow);
            transition: transform 220ms cubic-bezier(0.25, 0.1, 0.25, 1),
                        box-shadow 220ms cubic-bezier(0.25, 0.1, 0.25, 1);
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: var(--apple-shadow-hover);
        }
        [data-testid="stMetricLabel"] {
            color: var(--apple-muted) !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
        }
        [data-testid="stMetricValue"] {
            color: var(--apple-text) !important;
            font-size: 1.65rem !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em !important;
        }

        /* Apple Segmented Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background: rgba(118, 118, 128, 0.10);
            padding: 5px;
            border-radius: 999px;
            border: 1px solid rgba(0, 0, 0, 0.04);
            width: fit-content;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 999px;
            padding: 7px 18px;
            font-weight: 500;
            font-size: 0.9rem;
            color: var(--apple-muted);
            background: transparent;
            border: none !important;
            transition: all 200ms ease-out;
        }
        .stTabs [aria-selected="true"] {
            background: var(--apple-surface-solid) !important;
            color: var(--apple-text) !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        }
        .stTabs [data-baseweb="tab-highlight"] {
            display: none;
        }

        /* Secondary & File Uploader Buttons */
        .stButton > button, .stDownloadButton > button {
            border-radius: 999px !important;
            font-weight: 500 !important;
            background: #FFFFFF !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
            transition: transform 180ms ease-out, box-shadow 180ms ease-out, background 180ms ease-out !important;
        }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background: var(--apple-accent) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 2px 10px rgba(0, 113, 227, 0.25);
        }
        .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
            background: var(--apple-accent-hover) !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 14px rgba(0, 113, 227, 0.35);
        }
        .stButton > button[kind="secondary"]:hover, .stDownloadButton > button[kind="secondary"]:hover {
            transform: translateY(-1px);
            box-shadow: var(--apple-shadow);
        }

        /* Inputs, Expanders & Dataframes */
        .stTextInput input, .stNumberInput input, [data-testid="stFileUploader"] section {
            border-radius: var(--apple-control-radius) !important;
            border-color: var(--apple-border) !important;
            background: #FFFFFF !important;
            color: var(--apple-text) !important;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stMarkdownContainer"] p {
            color: var(--apple-text);
        }
        [data-testid="stExpander"], [data-testid="stDataFrame"] {
            border-radius: var(--apple-radius) !important;
            border: 1px solid var(--apple-border) !important;
            background: var(--apple-surface-solid);
            box-shadow: var(--apple-shadow);
            overflow: hidden;
        }

        /* Hero Banner Card */
        .apple-hero {
            background: var(--apple-surface);
            backdrop-filter: blur(22px) saturate(180%);
            -webkit-backdrop-filter: blur(22px) saturate(180%);
            border: 1px solid var(--apple-border);
            border-radius: 22px;
            padding: 22px 26px;
            margin-bottom: 18px;
            box-shadow: var(--apple-shadow);
        }
        .apple-hero-eyebrow {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--apple-accent);
            margin-bottom: 4px;
        }
        .apple-hero-title {
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            color: var(--apple-text);
            margin: 0 0 6px 0;
        }
        .apple-hero-sub {
            font-size: 0.96rem;
            color: var(--apple-muted);
            margin: 0;
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                transition: none !important;
                animation: none !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str, eyebrow: str = "Bioinformatics Lab") -> None:
    st.markdown(
        f"""
        <div class="apple-hero">
            <div class="apple-hero-eyebrow">{eyebrow}</div>
            <div class="apple-hero-title">{title}</div>
            <p class="apple-hero-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
