
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Locate the main AI Operations Agent project
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load API key from the main project's .env file
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"


def analyze_document(document_text):

    if not API_KEY:
        raise ValueError(
            "Gemini API key not found. "
            "Check the main project's .env file."
        )

    if not document_text or not document_text.strip():
        raise ValueError("The document contains no readable text.")

    client = genai.Client(api_key=API_KEY)

    prompt = f"""
You are an intelligent AI Operations Assistant.

Analyze the operational document carefully.

Your tasks:

1. EXECUTIVE SUMMARY
   - Give a clear summary of the document.

2. TASK DETECTION
   - Identify all tasks mentioned.
   - Separate completed tasks and pending tasks.
   - Do not invent tasks.

3. TASK PRIORITY DETECTION
   Classify each task as:
   - High
   - Medium
   - Low
   - Not specified

   Use the urgency, deadlines and importance stated in
   the document. Do not assume a priority without evidence.

4. TASK ANALYSIS TABLE

   Create a Markdown table with these columns:
   - Task Name
   - Status
   - Priority
   - Deadline

   Use "Not specified" when information is unavailable.

5. DEADLINE DETECTION
   - Identify all mentioned deadlines.
   - Highlight upcoming deadlines when dates are clear.
   - Never invent dates.

6. IMPORTANT OBSERVATIONS
   - Identify delays, risks and incomplete work.

7. RECOMMENDED NEXT ACTIONS
   - Suggest practical actions to improve operations.
   - Prioritize urgent pending tasks.

IMPORTANT:
- Use only information supported by the document.
- Do not invent facts, tasks or deadlines.
- Keep the analysis professional and easy to understand.

DOCUMENT:

{document_text}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
