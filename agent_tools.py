
import os
import json
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from tools import execute_tool, save_agent_report


# Load API key from the main project
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"


def run_agent(document_text):

    if not API_KEY:
        raise ValueError(
            "Gemini API key not found in the main project's .env file."
        )

    if not document_text or not document_text.strip():
        raise ValueError("Document text is empty.")

    client = genai.Client(api_key=API_KEY)

    # STEP 1: ASK GEMINI TO CREATE A TOOL PLAN

    prompt = f"""
You are an intelligent AI Operations Agent.

Analyze the document and decide which Python tools are useful.

Available tools:

1. document_info
   Gets document word count, character count and processing time.

2. pending_tasks
   Extracts tasks listed under the Pending Tasks section.

Select the tools required for the document.
Select both tools when both are useful.

Return ONLY valid JSON.
Do not include Markdown code fences.

Required JSON format:

{{
    "tools": ["document_info", "pending_tasks"],
    "reason": "Explain why these tools were selected."
}}

DOCUMENT:

{document_text}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    # STEP 2: PARSE GEMINI RESPONSE

    raw_response = (response.text or "").strip()

    print("\nGemini Raw Response:")
    print(repr(raw_response))

    raw_response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        raw_response,
        flags=re.IGNORECASE
    ).strip()

    try:
        plan = json.loads(raw_response)

    except (json.JSONDecodeError, TypeError):
        raise ValueError(
            "Gemini returned an invalid tool plan. "
            "Check the raw response above."
        )

    # STEP 3: VALIDATE TOOL SELECTION

    allowed_tools = {
        "document_info",
        "pending_tasks"
    }

    if not isinstance(plan, dict):
        raise ValueError("Invalid tool plan format.")

    selected_tools = plan.get("tools", [])

    if not isinstance(selected_tools, list) or not selected_tools:
        raise ValueError("No valid tools were selected.")

    if any(
        not isinstance(tool, str) or tool not in allowed_tools
        for tool in selected_tools
    ):
        raise ValueError("Gemini selected an unsupported tool.")

    selected_tools = list(dict.fromkeys(selected_tools))

    # STEP 4: EXECUTE PYTHON TOOLS

    results = {}

    for tool_name in selected_tools:

        print(f"\nExecuting tool: {tool_name}")

        tool_result = execute_tool(
            tool_name,
            document_text
        )

        results[tool_name] = tool_result

        print("Tool completed successfully.")

    # STEP 5: GENERATE EXECUTION REPORT

    report = f"""
AI OPERATIONS AGENT
EXECUTION REPORT

Reason for tool selection:
{plan.get("reason", "Not provided")}

SELECTED TOOLS:
{selected_tools}

TOOL EXECUTION RESULTS:
"""

    for tool_name, result in results.items():

        report += f"\n{tool_name.upper()}:\n"
        report += f"{result}\n"

    # STEP 6: SAVE REPORT

    report_path = save_agent_report(report)

    print("\nAgent execution completed.")

    # STEP 7: RETURN RESULTS

    return {
        "plan": {
            "tools": selected_tools,
            "reason": plan.get("reason", "Not provided")
        },
        "results": results,
        "report": report,
        "report_path": report_path
    }
