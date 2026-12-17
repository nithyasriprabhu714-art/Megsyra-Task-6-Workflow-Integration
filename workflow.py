
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in the main project .env file.")

client = genai.Client(api_key=API_KEY)
MODEL = "gemini-3.5-flash-lite"


def extract_text(file_path):
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if extension == ".docx":
        document = Document(str(path))
        return "\n".join(p.text for p in document.paragraphs)

    if extension == ".txt":
        return path.read_text(encoding="utf-8")

    raise ValueError("Supported formats: PDF, DOCX and TXT")


def process_document(file_path):
    text = extract_text(file_path)

    if not text.strip():
        raise ValueError("No readable text found in this document.")

    prompt = f"""
    You are an AI document workflow assistant.

    Analyze the following document and generate a structured report.

    Include:
    1. Executive Summary
    2. Key Information
    3. Important Tasks
    4. Completed Activities
    5. Pending Activities
    6. Recommended Next Actions

    Only use information present in the document.
    Do not invent facts, deadlines or tasks.

    DOCUMENT:
    {text[:30000]}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    report = response.text

    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    report_path = output_dir / "workflow_report.txt"
    report_path.write_text(report, encoding="utf-8")

    return report, report_path
