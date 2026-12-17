
import streamlit as st

from document_processor import extract_text, process_document
from ai_agent import analyze_document
from report_generator import generate_report
from agent_tools import run_agent
from evaluation import evaluate_response

from rag_engine import (
    build_knowledge_base_from_documents,
    answer_question
)


# ====================================================
# PAGE CONFIGURATION
# ====================================================

st.set_page_config(
    page_title="AI Operations Agent",
    page_icon="📊",
    layout="wide"
)


# ====================================================
# SESSION STATE
# ====================================================

defaults = {
    "documents_processed": 0,
    "reports_generated": 0,
    "rag_knowledge_base": [],
    "rag_document_names": [],
    "rag_last_answer": "",
    "rag_last_context": "",
    "rag_last_sources": [],
    "agent_result": None,
    "evaluation_result": None,
    "document_text_for_evaluation": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ====================================================
# CUSTOM STYLING
# ====================================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
}

.header {
    padding: 25px;
    border-radius: 15px;
    background: linear-gradient(120deg, #172554, #2563eb);
    color: white;
    margin-bottom: 25px;
}

.header h1 {
    color: white;
}

[data-testid="stMetric"] {
    background: #ffffff;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
    min-height: 115px;
}

[data-testid="stMetricLabel"] p {
    color: #475569 !important;
    font-size: 15px;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #1d4ed8 !important;
    font-size: 32px;
    font-weight: 700;
}

</style>
""", unsafe_allow_html=True)


# ====================================================
# HEADER
# ====================================================

st.markdown("""
<div class="header">
    <h1>AI Operations Agent</h1>
    <p>Intelligent document analysis and operational insights</p>
</div>
""", unsafe_allow_html=True)


# ====================================================
# SIDEBAR
# ====================================================

with st.sidebar:

    st.title("Navigation")

    st.markdown("### AI Operations Agent")

    st.write("Upload, analyse and generate reports.")

    st.divider()

    st.caption("Powered by Gemini AI")


# ====================================================
# DASHBOARD
# ====================================================

st.subheader("Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Documents Processed",
        st.session_state.documents_processed
    )

with col2:
    st.metric(
        "Reports Generated",
        st.session_state.reports_generated
    )

with col3:
    st.metric("System Status", "Ready")

st.divider()


# ====================================================
# T1 / T3 - DOCUMENT INTELLIGENCE
# ====================================================

st.header("AI Operations Document Analysis")

st.write(
    "Upload operational documents to extract information, "
    "identify tasks and generate AI reports."
)

uploaded_file = st.file_uploader(
    "Choose your document",
    type=["pdf", "docx", "txt", "csv", "xlsx"],
    help="Supported formats: PDF, Word, TXT, CSV and Excel.",
    key="operations_uploader"
)


if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button("Analyze Document", type="primary"):

        try:

            uploaded_file.seek(0)

            with st.spinner("Processing document..."):

                processing_result = process_document(uploaded_file)

                document_text = processing_result["extracted_text"]

            if not document_text.strip():

                st.error("No readable text found.")

            else:

                with st.spinner(
                    "Gemini AI is analysing your document..."
                ):

                    result = analyze_document(document_text)

                with st.spinner("Generating your report..."):

                    report_path = generate_report(result)

                st.session_state["analysis"] = result

                st.session_state["document_text_for_evaluation"] = (
                    document_text
                )

                st.session_state["report_path"] = report_path

                st.session_state["document_metadata"] = (
                    processing_result["metadata"]
                )

                st.session_state["document_statistics"] = {
                    "characters": processing_result["character_count"],
                    "words": processing_result["word_count"],
                    "status": processing_result["status"]
                }

                st.session_state["evaluation_result"] = None

                st.session_state.documents_processed += 1
                st.session_state.reports_generated += 1

                st.success("Analysis completed successfully!")

                st.rerun()

        except Exception as error:

            st.error(f"Document processing failed: {error}")


# ====================================================
# T3 - DOCUMENT PROCESSING DETAILS
# ====================================================

if "document_metadata" in st.session_state:

    st.divider()

    st.subheader("Document Processing Details")

    metadata = st.session_state["document_metadata"]

    statistics = st.session_state["document_statistics"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("File Format", metadata["file_format"])

    with col2:
        st.metric("File Size", f'{metadata["file_size_kb"]} KB')

    with col3:
        st.metric("Word Count", statistics["words"])

    st.write(f'**Filename:** {metadata["filename"]}')

    st.write(f'**Character Count:** {statistics["characters"]}')

    st.write(f'**Processing Status:** {statistics["status"]}')


# ====================================================
# DISPLAY AI ANALYSIS
# ====================================================

if "analysis" in st.session_state:

    st.divider()

    st.subheader("AI Operational Analysis")

    st.markdown(st.session_state["analysis"])

    st.divider()

    st.subheader("Download Your Report")

    report_path = st.session_state.get("report_path")

    if report_path:

        try:

            with open(report_path, "rb") as file:

                st.download_button(
                    label="Download Operational Report",
                    data=file.read(),
                    file_name="operations_report.txt",
                    mime="text/plain",
                    type="primary"
                )

        except FileNotFoundError:

            st.error("Report file could not be found.")


# ====================================================
# T4 - AI AGENT AUTOMATION
# ====================================================

st.divider()

st.header("AI Agent Automation")

st.write(
    "The AI Agent automatically selects appropriate Python tools, "
    "executes them and generates an execution report."
)

if uploaded_file is not None:

    st.info(f"Agent input document: {uploaded_file.name}")

    if st.button("Run AI Agent", type="primary", key="run_agent"):

        try:

            uploaded_file.seek(0)

            with st.spinner("Processing document for the AI Agent..."):

                processing_result = process_document(uploaded_file)

                document_text = processing_result["extracted_text"]

            with st.spinner(
                "Gemini is selecting and executing the tools..."
            ):

                agent_result = run_agent(document_text)

            st.session_state["agent_result"] = agent_result

            st.success("AI Agent execution completed successfully!")

            st.rerun()

        except Exception as error:

            st.error(f"Agent execution failed: {error}")


else:

    st.info(
        "Upload a document in the Document Analysis section "
        "to use the AI Agent."
    )


# ====================================================
# DISPLAY AGENT RESULTS
# ====================================================

if st.session_state["agent_result"] is not None:

    agent_result = st.session_state["agent_result"]

    st.subheader("Selected Tools")

    for tool_name in agent_result["plan"]["tools"]:
        st.write(f"✓ {tool_name}")

    st.subheader("Reason for Tool Selection")
    st.write(agent_result["plan"]["reason"])

    st.divider()
    st.subheader("Tool Execution Results")

    results = agent_result["results"]

    if "pending_tasks" in results:

        pending_tasks = results["pending_tasks"]
        st.markdown("### Pending Tasks")

        if pending_tasks:

            st.metric("Pending Tasks Detected", len(pending_tasks))

            for index, task in enumerate(pending_tasks, start=1):

                with st.container(border=True):
                    col1, col2 = st.columns([4, 1])

                    with col1:
                        st.markdown(f"**{index}. {task}**")

                    with col2:
                        st.warning("Pending")

        else:
            st.success("No pending tasks found in this document.")

    for tool_name, tool_result in results.items():

        if tool_name != "pending_tasks":
            with st.expander(tool_name.upper(), expanded=True):
                st.json(tool_result)

    st.divider()
    st.subheader("Agent Execution Report")

    st.download_button(
        label="Download Agent Report",
        data=agent_result["report"],
        file_name="agent_execution_report.txt",
        mime="text/plain",
        key="download_agent_report"
    )


# ====================================================
# T2 - MULTI-DOCUMENT RAG KNOWLEDGE ASSISTANT
# ====================================================

st.divider()

st.header("AI Knowledge Assistant")

st.write(
    "Upload multiple knowledge documents and ask questions. "
    "The AI retrieves relevant document sections before answering."
)


rag_files = st.file_uploader(
    "Upload knowledge documents",
    type=["pdf", "docx", "txt", "csv"],
    accept_multiple_files=True,
    key="rag_uploader"
)


# ====================================================
# BUILD KNOWLEDGE BASE
# ====================================================

if rag_files:

    st.success(f"{len(rag_files)} document(s) selected.")

    if st.button("Build Knowledge Base", key="build_rag"):

        try:

            documents = []

            for rag_file in rag_files:

                rag_file.seek(0)

                document_text = extract_text(rag_file)

                if document_text.strip():

                    documents.append({
                        "name": rag_file.name,
                        "text": document_text
                    })

            if not documents:

                st.warning(
                    "No readable text found in the uploaded documents."
                )

            else:

                with st.spinner(
                    "Processing documents and creating embeddings..."
                ):

                    knowledge_base = (
                        build_knowledge_base_from_documents(documents)
                    )

                if knowledge_base:

                    st.session_state.rag_knowledge_base = knowledge_base

                    st.session_state.rag_document_names = [
                        document["name"]
                        for document in documents
                    ]

                    # Clear the previous RAG evaluation context
                    st.session_state["rag_last_answer"] = ""
                    st.session_state["rag_last_context"] = ""
                    st.session_state["rag_last_sources"] = []
                    st.session_state["evaluation_result"] = None

                    st.success(
                        "Knowledge base created successfully! "
                        f"Documents: {len(documents)} | "
                        f"Chunks: {len(knowledge_base)}"
                    )

                else:

                    st.warning("No document chunks could be created.")

        except Exception as error:

            st.error(f"Knowledge base error: {error}")


# ====================================================
# ASK QUESTIONS TO MULTIPLE DOCUMENTS
# ====================================================

if st.session_state.rag_knowledge_base:

    st.divider()

    st.subheader("Ask Your Documents")

    st.write("Active knowledge documents:")

    for name in st.session_state.rag_document_names:

        st.write(f"📄 {name}")

    question = st.text_input(
        "Enter your question:",
        key="rag_question"
    )

    if st.button("Ask AI", key="ask_rag"):

        if question.strip():

            try:

                with st.spinner(
                    "Searching documents and generating an answer..."
                ):

                    result = answer_question(
                        question,
                        st.session_state.rag_knowledge_base
                    )

                # Store the latest RAG answer and retrieved evidence
                st.session_state["rag_last_answer"] = result["answer"]
                st.session_state["rag_last_context"] = result.get(
                    "context", ""
                )
                st.session_state["rag_last_sources"] = result["sources"]

                # Clear evaluation from the previous answer
                st.session_state["evaluation_result"] = None

                st.markdown("### AI Answer")

                st.write(result["answer"])

                st.markdown("### Source References")

                if result["sources"]:

                    unique_sources = {
                        (
                            source["document"],
                            source["section"]
                        )
                        for source in result["sources"]
                    }

                    for document, section in sorted(unique_sources):

                        st.write(
                            f"**{document}** — Section {section}"
                        )

                else:

                    st.info("No source references available.")

            except Exception as error:

                st.error(f"Question answering error: {error}")

        else:

            st.warning("Please enter a question.")


# ====================================================
# T5 - AI RESPONSE EVALUATION
# ====================================================

st.divider()

st.header("AI Response Evaluation")

st.write(
    "Evaluate AI-generated answers against the source evidence "
    "used to produce them, using keyword-based relevance and grounding checks."
)

evaluation_sources = {}

if st.session_state["document_text_for_evaluation"]:

    evaluation_sources["Main uploaded document (T1/T3)"] = (
        st.session_state["document_text_for_evaluation"]
    )

if st.session_state["rag_last_context"]:

    evaluation_sources["Latest retrieved RAG context (T2)"] = (
        st.session_state["rag_last_context"]
    )


if evaluation_sources:

    source_choice = st.selectbox(
        "Choose the source used to generate the answer:",
        options=list(evaluation_sources.keys()),
        key="evaluation_source_choice"
    )

    evaluation_answer = st.text_area(
        "Enter AI-generated answer:",
        placeholder="Paste the AI-generated answer here...",
        key="evaluation_answer"
    )

    expected_keywords_input = st.text_input(
        "Expected keywords (comma-separated):",
        placeholder="Example: operations, pending tasks, approval",
        key="expected_keywords"
    )

    if st.button("Evaluate Response", key="evaluate_response"):

        st.session_state["evaluation_result"] = None

        if not evaluation_answer.strip():

            st.warning("Please enter an AI-generated answer.")

        else:

            expected_keywords = [
                word.strip()
                for word in expected_keywords_input.split(",")
                if word.strip()
            ]

            try:

                evaluation_result = evaluate_response(
                    answer=evaluation_answer,
                    source_text=evaluation_sources[source_choice],
                    expected_keywords=expected_keywords or None
                )

                st.session_state["evaluation_result"] = evaluation_result

                st.session_state["evaluation_source_used"] = source_choice

            except Exception as error:

                st.error(f"Evaluation failed: {error}")

    if st.session_state["evaluation_result"] is not None:

        result = st.session_state["evaluation_result"]

        st.subheader("Evaluation Results")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Relevance Score",
                (
                    f'{result["relevance_score"]}%'
                    if result["relevance_score"] is not None
                    else "Not calculated"
                )
            )

        with col2:

            st.metric(
                "Grounding Score",
                (
                    f'{result["grounding_score"]}%'
                    if result["grounding_score"] is not None
                    else "Not calculated"
                )
            )

        st.write(
            "**Evaluated against:**",
            st.session_state.get("evaluation_source_used", source_choice)
        )

        st.write("**Status:**", result["status"])

        st.subheader("Evaluation Warnings")

        for warning in result["warnings"]:

            st.write(f"- {warning}")

else:

    st.info(
        "Please upload and analyze a document or ask a question "
        "in the RAG Knowledge Assistant first to enable evaluation."
    )


# ====================================================
# FOOTER
# ====================================================

st.divider()

st.caption(
    "AI Operations Agent | Document Intelligence | "
    "Multi-Document RAG | AI Agent Automation | "
    "Response Evaluation | Powered by Gemini"
)
