# main.py
import streamlit as st
from pages.ai_detection import show_pdf_detection_page
from pages.humanize_text import show_humanize_page
from utils.ui import render_feature_card, render_footer, render_hero, render_navbar, render_section_label


def main():
    st.set_page_config(
        page_title="ChillKaga — AI Detection & Plagiarism",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Main"

    current = st.session_state["current_page"]
    render_navbar(current)

    if current == "PDF Detection & Annotation":
        show_pdf_detection_page()
    elif current == "Humanize AI Text":
        show_humanize_page()
    else:
        show_main_page()


def show_main_page():
    render_hero(
        badge="ChillKaga",
        title="Your chill academic integrity toolkit",
        subtitle="Detect AI in PDFs, check plagiarism across submissions, humanize text with citation protection, and manage instructor assignments.",
    )

    render_section_label("Choose a tool")
    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_feature_card(
            "🔍",
            "PDF Detection & Annotation",
            "Classify every sentence as human-written or AI-generated. Download a color-coded PDF and explore interactive charts.",
        )
        if st.button("Open PDF Detection", type="primary", use_container_width=True, key="home_pdf"):
            st.session_state["current_page"] = "PDF Detection & Annotation"
            st.rerun()

    with col2:
        render_feature_card(
            "✍️",
            "AI Text Humanizer",
            "Expand contractions, swap synonyms, and add academic transitions — with automatic citation protection built in.",
        )
        if st.button("Open Humanizer", type="primary", use_container_width=True, key="home_humanize"):
            st.session_state["current_page"] = "Humanize AI Text"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    render_section_label("How it works")

    steps = st.columns(4)
    step_data = [
        ("1", "Pick a tool", "Detection or humanization"),
        ("2", "Add content", "Upload a PDF or paste text"),
        ("3", "Process", "AI models analyze or rewrite"),
        ("4", "Export", "Download results instantly"),
    ]
    for col, (num, title, desc) in zip(steps, step_data):
        with col:
            st.markdown(
                f"""
                <div class="panel" style="text-align:center;padding:1.25rem;">
                    <div style="font-size:1.5rem;font-weight:700;color:#818cf8;margin-bottom:0.35rem;">{num}</div>
                    <div style="font-weight:600;color:#f1f5f9;margin-bottom:0.25rem;">{title}</div>
                    <div style="font-size:0.8rem;color:#64748b;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    render_footer()
    st.markdown(
        '<div class="footer-note">Run <code>.\start.ps1</code> → everything at <a href="http://localhost:3000" style="color:#2dd4bf;">localhost:3000</a></div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
