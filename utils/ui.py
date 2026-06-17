"""Shared Streamlit UI components and styling."""

import streamlit as st

PAGES = {
    "Main": "Home",
    "PDF Detection & Annotation": "AI Detection",
    "Humanize AI Text": "Humanizer",
}


def inject_global_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1100px;
        }

        .app-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.85rem 1.25rem;
            margin-bottom: 2rem;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(20,184,166,0.15), rgba(45,212,191,0.08));
            border: 1px solid rgba(45,212,191,0.25);
            backdrop-filter: blur(12px);
        }

        .app-brand {
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #f8fafc;
        }

        .app-brand span {
            background: linear-gradient(90deg, #2dd4bf, #14b8a6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero {
            text-align: center;
            padding: 2.5rem 1rem 2rem;
            margin-bottom: 2rem;
        }

        .hero-badge {
            display: inline-block;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #5eead4;
            background: rgba(20,184,166,0.15);
            border: 1px solid rgba(45,212,191,0.35);
            margin-bottom: 1rem;
        }

        .hero h1 {
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 700;
            letter-spacing: -0.03em;
            line-height: 1.15;
            margin: 0 0 0.75rem;
            color: #f8fafc;
        }

        .hero p {
            font-size: 1.05rem;
            color: #94a3b8;
            max-width: 620px;
            margin: 0 auto;
            line-height: 1.6;
        }

        .feature-card {
            padding: 1.35rem 1.25rem;
            border-radius: 14px;
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(148,163,184,0.12);
            height: 100%;
            transition: border-color 0.2s, transform 0.2s;
        }

        .feature-card:hover {
            border-color: rgba(45,212,191,0.45);
            transform: translateY(-2px);
        }

        .feature-card .icon {
            font-size: 1.75rem;
            margin-bottom: 0.65rem;
        }

        .feature-card h3 {
            font-size: 1.05rem;
            font-weight: 600;
            color: #f1f5f9;
            margin: 0 0 0.5rem;
        }

        .feature-card p {
            font-size: 0.875rem;
            color: #94a3b8;
            line-height: 1.55;
            margin: 0;
        }

        .section-label {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #2dd4bf;
            margin-bottom: 0.5rem;
        }

        .panel {
            padding: 1.5rem;
            border-radius: 16px;
            background: rgba(255,255,255,0.02);
            border: 1px solid rgba(148,163,184,0.1);
            margin-bottom: 1.25rem;
        }

        .stat-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 500;
            color: #cbd5e1;
            background: rgba(20,184,166,0.12);
            border: 1px solid rgba(20,184,166,0.2);
        }

        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(148,163,184,0.1);
            border-radius: 12px;
            padding: 0.75rem 1rem;
        }

        div[data-testid="stMetric"] label {
            color: #94a3b8 !important;
        }

        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #f8fafc !important;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #14b8a6, #2dd4bf);
            border: none;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.6rem 1.25rem;
            transition: opacity 0.2s, transform 0.15s;
        }

        .stButton > button[kind="primary"]:hover {
            opacity: 0.92;
            transform: translateY(-1px);
            border: none;
            color: white;
        }

        .stButton > button[kind="secondary"] {
            border-radius: 10px;
            border: 1px solid rgba(148,163,184,0.25);
            background: rgba(255,255,255,0.04);
            color: #e2e8f0;
        }

        .stTextArea textarea, .stTextInput input {
            border-radius: 12px !important;
            border: 1px solid rgba(148,163,184,0.2) !important;
            background: rgba(15,15,18,0.6) !important;
        }

        .stFileUploader section {
            border-radius: 14px;
            border: 1px dashed rgba(45,212,191,0.4);
            background: rgba(20,184,166,0.05);
        }

        .stDownloadButton > button {
            border-radius: 10px;
        }

        hr {
            border-color: rgba(148,163,184,0.12);
            margin: 1.75rem 0;
        }

        .footer-note {
            text-align: center;
            font-size: 0.8rem;
            color: #64748b;
            margin-top: 2.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_navbar(current_page: str):
    inject_global_styles()
    cols = st.columns([2] + [1] * len(PAGES))
    with cols[0]:
        st.markdown(
            '<div class="app-brand">Chill<span>Kaga</span></div>',
            unsafe_allow_html=True,
        )
    for i, (page_key, label) in enumerate(PAGES.items(), start=1):
        with cols[i]:
            btn_type = "primary" if page_key == current_page else "secondary"
            if st.button(label, key=f"nav_{page_key}", type=btn_type, use_container_width=True):
                if page_key != current_page:
                    st.session_state["current_page"] = page_key
                    st.rerun()


def render_hero(badge: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-badge">{badge}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_feature_card(icon: str, title: str, description: str):
    st.markdown(
        f"""
        <div class="feature-card">
            <div class="icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_label(text: str):
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def render_footer():
    st.markdown(
        '<div class="footer-note">Processing runs locally — your documents never leave this session.</div>',
        unsafe_allow_html=True,
    )
