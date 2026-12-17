# AI Operations Agent

An AI-powered operations assistant designed to simplify document analysis, knowledge retrieval, task automation, and operational reporting.

## Project Overview

The AI Operations Agent helps users process business documents, extract useful information, summarize reports, identify pending tasks, and ask questions about uploaded documents.

The application combines Google's Gemini API with Python and Streamlit to provide an interactive AI-powered workflow.

## Features

- **Document Intelligence:** Extracts and analyzes information from PDF, DOCX, TXT, CSV, and XLSX files.
- **AI Knowledge Assistant:** Uses Retrieval-Augmented Generation (RAG) to answer questions based on uploaded documents.
- **AI Agent Automation:** Identifies and executes supported tools for document information and pending-task extraction.
- **Response Evaluation:** Evaluates AI responses using keyword-based relevance and grounding checks.
- **Report Generation:** Generates downloadable operational reports.
- **Interactive Dashboard:** Provides a user-friendly interface using Streamlit.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- Google GenAI SDK
- PyPDF
- python-docx
- OpenPyXL
- Pandas
- Python-dotenv

## Supported Document Formats

| Feature | Supported formats |
|---|---|
| Document analysis | PDF, DOCX, TXT, CSV, XLSX |
| Knowledge assistant (RAG) | PDF, DOCX, TXT, CSV |

## Project Structure

```text
AI-Operations-Agent/
│
├── documents/
│   └── sample.pdf
│
├── outputs/
│
├── app.py
├── ai_agent.py
├── agent_tools.py
├── document_processor.py
├── evaluation.py
├── rag_engine.py
├── report_generator.py
├── tools.py
│
├── test_agent.py
├── test_ai.py
├── test_evaluation.py
├── test_processor.py
├── test_rag.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nithyasriprabhu714-art/AI-Operations-Agent.git
cd AI-Operations-Agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For Git Bash:

```bash
source venv/Scripts/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root directory.

Add your Gemini API key:

```text
GEMINI_API_KEY=your_actual_api_key
```

Obtain an API key through Google AI Studio.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal to access the application.

## Internship Task Implementation

| Task | Implementation |
|---|---|
| T1 – LLM Application | Gemini API integration and structured prompting |
| T2 – RAG Assistant | Document-based knowledge retrieval and question answering |
| T3 – Document Intelligence | Document extraction, analysis, and summarization |
| T4 – AI Agent | Tool selection and execution for operational tasks |
| T5 – Response Evaluation | Keyword-based relevance and grounding evaluation |
| T6 – Workflow Integration | Integrated Streamlit application combining the AI modules |

## Response Evaluation Note

The current evaluation module uses keyword-based matching to calculate relevance, grounding, and keyword coverage scores. These scores are heuristic checks and should not be interpreted as a complete semantic hallucination-detection system.

## Project Purpose

This project demonstrates how AI technologies can support routine operational workflows by combining document processing, knowledge retrieval, task automation, and structured reporting in one application.

## Developer

Developed as part of the MEGTHIRAN Internship Programme at MEGSYRA SOLUTIONS.

**Project:** AI Operations Agent  
**Project ID:** 26T-M2-AIML-P03