# pages/pdf_detection.py
import streamlit as st
import pandas as pd
import altair as alt
from utils.pdf_utils import extract_text_from_pdf, generate_annotated_pdf
from utils.ai_detection_utils import classify_text_hf
from utils.ui import render_feature_card, render_hero, render_section_label


LEGEND = {
    "Human-written": ("#66CC99", "Original human content"),
    "Human-written & AI-refined": ("#6699FF", "Human text with AI polish"),
    "AI-generated & AI-refined": ("#ff9900", "AI text with human edits"),
    "AI-generated": ("#ff6666", "Fully AI-generated"),
}


def show_pdf_detection_page():
    render_hero(
        badge="PDF Analysis",
        title="AI Content Detection",
        subtitle="Upload a PDF to classify each sentence and download a color-coded annotated version with interactive breakdown charts.",
    )

    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        render_feature_card("📄", "Smart extraction", "Pulls selectable text while preserving document structure.")
    with col2:
        render_feature_card("🤖", "Sentence-level AI scan", "Four-way classification per sentence using Hugging Face models.")
    with col3:
        render_feature_card("🎨", "Annotated export", "Download a highlighted PDF with a clear color legend.")

    render_section_label("Upload document")

    if "classification_map" not in st.session_state:
        st.session_state["classification_map"] = None
    if "percentages" not in st.session_state:
        st.session_state["percentages"] = None
    if "annotated_pdf" not in st.session_state:
        st.session_state["annotated_pdf"] = None
    if "original_pdf_text" not in st.session_state:
        st.session_state["original_pdf_text"] = ""
    if "pdf_processed" not in st.session_state:
        st.session_state["pdf_processed"] = False
    if "current_pdf_name" not in st.session_state:
        st.session_state["current_pdf_name"] = None

    uploaded_pdf = st.file_uploader(
        "Drop your PDF here",
        type=["pdf"],
        label_visibility="collapsed",
    )
    st.caption("PDF only · up to 200 MB · selectable text required (not scanned images)")

    if uploaded_pdf and st.session_state.get("current_pdf_name") != uploaded_pdf.name:
        st.session_state["pdf_processed"] = False
        st.session_state["current_pdf_name"] = uploaded_pdf.name
        st.session_state["classification_map"] = None
        st.session_state["percentages"] = None
        st.session_state["annotated_pdf"] = None
        st.session_state["original_pdf_text"] = ""

    if uploaded_pdf:
        if not st.session_state["pdf_processed"]:
            pdf_bytes = uploaded_pdf.read()

            with st.status("Analyzing document…", expanded=True) as status:
                st.write("Extracting text from PDF…")
                extracted = extract_text_from_pdf(pdf_bytes)
                st.session_state["original_pdf_text"] = extracted

                if not st.session_state["original_pdf_text"].strip():
                    status.update(label="Extraction failed", state="error")
                    st.error("No selectable text found. Try a text-based PDF instead of a scanned image.")
                    st.session_state["pdf_processed"] = False
                    return

                st.write("Running AI detection on each sentence…")
                c_map, pcts = classify_text_hf(st.session_state["original_pdf_text"])
                st.session_state["classification_map"] = c_map
                st.session_state["percentages"] = pcts

                st.write("Building annotated PDF…")
                st.session_state["annotated_pdf"] = generate_annotated_pdf(
                    pdf_bytes, st.session_state["classification_map"]
                )
                status.update(label="Analysis complete", state="complete")

            st.session_state["pdf_processed"] = True
            st.rerun()

        if st.session_state["percentages"]:
            render_section_label("Results")

            pcts = st.session_state["percentages"]
            m1, m2, m3, m4 = st.columns(4)
            metrics = [
                (m1, "Human", pcts.get("Human-written", 0), "#66CC99"),
                (m2, "Human + AI", pcts.get("Human-written & AI-refined", 0), "#6699FF"),
                (m3, "AI + Human", pcts.get("AI-generated & AI-refined", 0), "#ff9900"),
                (m4, "AI", pcts.get("AI-generated", 0), "#ff6666"),
            ]
            for col, label, value, _ in metrics:
                with col:
                    st.metric(label, f"{value:.1f}%")

            df = pd.DataFrame({
                "Category": list(pcts.keys()),
                "Percentage": list(pcts.values()),
            })
            color_scale = alt.Scale(
                domain=list(LEGEND.keys()),
                range=[LEGEND[k][0] for k in LEGEND],
            )
            chart = (
                alt.Chart(df)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    y=alt.Y("Category:N", sort="-x", title=None),
                    x=alt.X("Percentage:Q", title="Share (%)", scale=alt.Scale(domain=[0, 100])),
                    color=alt.Color("Category:N", scale=color_scale, legend=None),
                    tooltip=["Category:N", alt.Tooltip("Percentage:Q", format=".1f")],
                )
                .properties(height=280)
            )
            st.altair_chart(chart, use_container_width=True)

        if st.session_state["annotated_pdf"]:
            render_section_label("Download")
            st.download_button(
                "Download annotated PDF",
                data=st.session_state["annotated_pdf"],
                file_name="ai_analyzed_document.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )

            legend_cols = st.columns(4)
            for col, (category, (color, desc)) in zip(legend_cols, LEGEND.items()):
                with col:
                    st.markdown(
                        f'<span class="stat-pill" style="border-color:{color}55;background:{color}18;">'
                        f'<span style="color:{color};">●</span> {category.split()[0]}</span>',
                        unsafe_allow_html=True,
                    )

            with st.expander("View extracted text"):
                st.text_area(
                    "Extracted content",
                    st.session_state["original_pdf_text"],
                    height=200,
                    label_visibility="collapsed",
                )
    else:
        st.info("Upload a PDF above to begin analysis.")
        st.session_state["pdf_processed"] = False
        st.session_state["current_pdf_name"] = None
