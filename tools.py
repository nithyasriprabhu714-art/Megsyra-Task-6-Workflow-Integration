
import os
import csv
from pathlib import Path
from datetime import datetime


# Task 6 project directory
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"


def get_document_info(document_text):
    """Get basic information about a document."""

    return {
        "character_count": len(document_text),
        "word_count": len(document_text.split()),
        "processed_at": datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )
    }


def find_pending_tasks(document_text):
    """Extract pending tasks from pipe-separated,
    CSV-style and normal text documents."""

    pending_tasks = []
    lines = document_text.splitlines()

    # METHOD 1: Pipe-separated documents
    if lines:
        headers = [
            item.strip().lower()
            for item in lines[0].split("|")
        ]

        task_aliases = ["task", "task name", "activity", "item"]
        status_aliases = ["status", "state"]

        task_index = next(
            (i for i, header in enumerate(headers)
             if header in task_aliases),
            None
        )

        status_index = next(
            (i for i, header in enumerate(headers)
             if header in status_aliases),
            None
        )

        if task_index is not None and status_index is not None:
            for line in lines[1:]:
                columns = [item.strip() for item in line.split("|")]

                if len(columns) > max(task_index, status_index):
                    task = columns[task_index]
                    status = columns[status_index].lower()

                    if status in ["pending", "not started"] and task:
                        pending_tasks.append(task)

            return pending_tasks

    # METHOD 2: CSV documents
    if lines:
        try:
            rows = list(csv.reader(lines))

            if rows:
                headers = [
                    item.strip().lower()
                    for item in rows[0]
                ]

                task_index = next(
                    (i for i, header in enumerate(headers)
                     if header in [
                         "task", "task name", "activity", "item"
                     ]),
                    None
                )

                status_index = next(
                    (i for i, header in enumerate(headers)
                     if header in ["status", "state"]),
                    None
                )

                if task_index is not None and status_index is not None:
                    for row in rows[1:]:
                        if len(row) > max(task_index, status_index):
                            task = row[task_index].strip()
                            status = row[status_index].strip().lower()

                            if status in ["pending", "not started"] and task:
                                pending_tasks.append(task)

                    return pending_tasks

        except (csv.Error, ValueError):
            pass

    # METHOD 3: Normal text documents
    inside_pending_section = False

    for line in lines:
        line = line.strip()

        if not line:
            continue

        lower_line = line.lower().strip(" :#-*")

        if lower_line in ["pending", "pending tasks"]:
            inside_pending_section = True
            continue

        if inside_pending_section:
            if any(
                section in lower_line
                for section in [
                    "completed tasks",
                    "completed",
                    "important observations",
                    "department:",
                    "date:"
                ]
            ):
                inside_pending_section = False
                continue

            pending_tasks.append(line)

    return pending_tasks


def save_agent_report(report_text):
    """Save an agent execution report in Task 6 outputs."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    file_path = OUTPUT_DIR / f"agent_report_{timestamp}.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(report_text)

    return str(file_path)


def execute_tool(tool_name, document_text):
    """Execute the requested Python tool."""

    if tool_name == "document_info":
        return get_document_info(document_text)

    elif tool_name == "pending_tasks":
        return find_pending_tasks(document_text)

    else:
        raise ValueError(f"Unknown tool: {tool_name}")
