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

# Folder input and Analyze button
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
            print(file_data)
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

    # Create panel-style tabs
    tab1, tab2 = st.tabs(["📄 Summary & Graph", "💬 Q&A Chat"])

    with tab1:
        st.subheader("📄 File Summaries & Source Viewer")
        for file in analyses:
            with st.expander(f"📘 {os.path.basename(file['file'])}"):
                col_summary, col_code = st.columns([1, 1])
                with col_summary:
                    st.markdown(file["summary"], unsafe_allow_html=True)
                    if file.get("docstrings"):
                        st.markdown("**Docstrings:**")
                        for name, doc in file["docstrings"].items():
                            st.markdown(f"- `{name}`: {doc}")
                with col_code:
                    st.markdown("**Full Code:**")
                    st.code(file["source"], language="python")


        st.subheader("🔗 Enhanced Dependency Graph")
        if st.session_state.get("graph_img_b64"):
            st.image(
                f"data:image/png;base64,{st.session_state.graph_img_b64}",
                use_container_width=False,  # Let us control width manually
                width=720  # Reduced width (in pixels) for better fit
            )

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

    with tab2:
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Title / header
        st.subheader("🤖 Codebase Chatbot")

        # Inject CSS to fix chat input at the bottom
        st.markdown("""
            <style>
            .fixed-bottom {
                position: fixed;
                bottom: 0;
                width: 100%;
                background-color: white;
                padding: 10px 0;
                box-shadow: 0 -2px 5px rgba(0, 0, 0, 0.1);
                z-index: 100;
            }
            .stChatInput > div {
                margin-bottom: 0 !important;
            }
            </style>
        """, unsafe_allow_html=True)

        # Show chat history in a scrollable container
        with st.container():
            for chat in st.session_state.chat_history:
                with st.chat_message("user"):
                    st.markdown(chat["question"])
                with st.chat_message("assistant"):
                    st.markdown(chat["answer"])

        # Create a placeholder div for input box fixed at bottom
        with st.container():
            st.markdown('<div class="fixed-bottom">', unsafe_allow_html=True)
            user_question = st.chat_input("Ask something about the codebase...")
            st.markdown('</div>', unsafe_allow_html=True)

            if user_question:
                try:
                    # Get answer from backend
                    answer = ask_codebase_question(user_question, analyses)

                    # Update history
                    st.session_state.chat_history.append({
                        "question": user_question,
                        "answer": answer
                    })

                    # Rerun the app to show updated history
                    st.rerun()

                except Exception as e:
                    st.error(f"Failed to answer question: {e}")
