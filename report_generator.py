
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"


def generate_report(ai_analysis):
    """Generate and save an AI operations report."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = OUTPUT_DIR / f"operations_report_{timestamp}.txt"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("AI OPERATIONS REPORT\n")
        file.write("=" * 50 + "\n\n")
        file.write(ai_analysis)

    return str(filename)
