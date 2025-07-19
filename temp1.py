import streamlit as st
import os
import base64

from analyzer import analyze_python_file
from utils import scan_python_files, image_to_base64
from groq_client import (
    generate_summary,
    generate_overall_summary_from_summaries,
    ask_codebase_question,
)
from graph_builder import build_global_dependency_graph

st.set_page_config(page_title="PyInspector", layout="wide")
st.title("👋 Welcome to PyInspector")

folder_path = st.text_input("Enter path to your Python project folder:", key="folder_input")

col_1, col_2, col_3 = st.columns([2, 2, 2])
with col_2:
    if st.button("Analyze"):
        if folder_path and os.path.isdir(folder_path):
            if st.session_state.get("folder_path") != folder_path:
                st.session_state.folder_path = folder_path
                st.session_state.pop("analyses", None)
                st.session_state.pop("overall_summary", None)
                st.session_state.pop("graph_img_b64", None)
                st.session_state.pop("graph_error", None)
            st.session_state.analysis_done = True
        else:
            st.error("Please enter a valid folder path.")

if st.session_state.get("analysis_done"):
    folder = st.session_state.folder_path
    code_files = scan_python_files(folder)

    if not code_files:
        st.warning("No Python files found in the folder.")
        st.stop()

    # Cache analyses
    if "analyses" not in st.session_state:
        analyses = []
        for file in code_files:
            file_data = analyze_python_file(file)
            try:
                summary = generate_summary(file_data)
            except Exception as e:
                summary = f"❌ Error generating summary: {e}"
            file_data["summary"] = summary
            analyses.append(file_data)
        st.session_state.analyses = analyses
    else:
        analyses = st.session_state.analyses

    # Cache overall summary
    if "overall_summary" not in st.session_state:
        file_summaries = [f["summary"] for f in analyses if "summary" in f]
        try:
            overall = generate_overall_summary_from_summaries(file_summaries)
        except Exception as e:
            overall = f"❌ Error generating overall summary: {e}"
        st.session_state.overall_summary = overall

    # Cache graph
    if "graph_img_b64" not in st.session_state:
        try:
            graph_img = build_global_dependency_graph(analyses)
            img_b64 = image_to_base64(graph_img)
            st.session_state.graph_img_b64 = img_b64
        except Exception as e:
            st.session_state.graph_img_b64 = None
            st.session_state.graph_error = str(e)

    st.markdown("---")

    col1, col2 = st.columns([5, 2])

    with col1:
        st.subheader("📄 File Summaries & Source Viewer")
        for file in analyses:
            with st.expander(f"📘 {os.path.basename(file['file'])}"):
                st.markdown(file["summary"], unsafe_allow_html=True)
                if file.get("docstrings"):
                    st.markdown("**Docstrings:**")
                    for name, doc in file["docstrings"].items():
                        st.markdown(f"- `{name}`: {doc}")
                # Code viewer
                if st.checkbox(f"Show full code for {os.path.basename(file['file'])}"):
                    st.code(file["source"], language="python")

        st.subheader("🔗 Enhanced Dependency Graph")
        if st.session_state.get("graph_img_b64"):
            st.image(f"data:image/png;base64,{st.session_state.graph_img_b64}", use_container_width=True)
        elif st.session_state.get("graph_error"):
            st.error(f"Failed to generate graph: {st.session_state.graph_error}")

        st.subheader("📘 Overall Project Summary")
        st.markdown(st.session_state.overall_summary, unsafe_allow_html=True)

        # Exportable report
        if st.button("Export as Markdown"):
            report_md = "# PyInspector Report\n\n"
            for f in analyses:
                report_md += f"## {os.path.basename(f['file'])}\n{f['summary']}\n\n"
            report_md += "## Overall Summary\n" + st.session_state.overall_summary
            b64 = base64.b64encode(report_md.encode()).decode()
            href = f'<a href="data:text/markdown;base64,{b64}" download="pyinspector_report.md">Download Report</a>'
            st.markdown(href, unsafe_allow_html=True)

    with col2:
        st.subheader("💬 Ask a Question About the Codebase")
        user_question = st.text_input("Ask a question (e.g., What does this project do?)", key="question_input")
        if st.button("Ask", key="ask_button"):
            if user_question:
                try:
                    answer = ask_codebase_question(user_question, analyses)
                    st.markdown(f"**Answer:** {answer}", unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Failed to answer question: {e}")
            else:
                st.warning("Please enter a question.")
