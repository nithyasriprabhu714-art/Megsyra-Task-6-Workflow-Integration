
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
import csv
import io
import os


SUPPORTED_FORMATS = [
    ".pdf",
    ".docx",
    ".txt",
    ".csv",
    ".xlsx"
]


def get_document_metadata(uploaded_file):
    """Extract basic metadata from an uploaded document."""

    file_name = uploaded_file.name
    extension = os.path.splitext(file_name)[1].lower()

    return {
        "filename": file_name,
        "file_format": extension.replace(".", "").upper(),
        "file_size_bytes": len(uploaded_file.getvalue()),
        "file_size_kb": round(
            len(uploaded_file.getvalue()) / 1024, 2
        )
    }


def extract_text(uploaded_file):
    """Extract text from supported document formats."""

    file_name = uploaded_file.name.lower()

    extension = os.path.splitext(file_name)[1]

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    try:

        uploaded_file.seek(0)

        # PDF support
        if extension == ".pdf":

            reader = PdfReader(uploaded_file)

            text = ""

            for page_number, page in enumerate(
                reader.pages,
                start=1
            ):

                page_text = page.extract_text()

                if page_text:

                    text += (
                        f"\n--- Page {page_number} ---\n"
                    )

                    text += page_text

            return text.strip()

        # Word support
        elif extension == ".docx":

            document = Document(uploaded_file)

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

            for table in document.tables:

                for row in table.rows:

                    text += "\n" + " | ".join(
                        cell.text
                        for cell in row.cells
                    )

            return text.strip()

        # Text file support
        elif extension == ".txt":

            return uploaded_file.getvalue().decode(
                "utf-8-sig",
                errors="replace"
            ).strip()

        # CSV support
        elif extension == ".csv":

            content = uploaded_file.getvalue().decode(
                "utf-8-sig",
                errors="replace"
            )

            rows = csv.reader(
                io.StringIO(content)
            )

            return "\n".join(
                " | ".join(row)
                for row in rows
            ).strip()

        # Excel support
        elif extension == ".xlsx":

            workbook = load_workbook(
                uploaded_file,
                read_only=True,
                data_only=True
            )

            text = ""

            try:

                for sheet in workbook.worksheets:

                    text += (
                        f"\n--- Sheet: {sheet.title} ---\n"
                    )

                    for row in sheet.iter_rows(
                        values_only=True
                    ):

                        text += " | ".join(
                            str(cell)
                            if cell is not None
                            else ""
                            for cell in row
                        ) + "\n"

            finally:

                workbook.close()

            return text.strip()

    except Exception as error:

        raise ValueError(
            f"Could not process {uploaded_file.name}: {error}"
        ) from error


def process_document(uploaded_file):
    """Extract document content and metadata."""

    metadata = get_document_metadata(uploaded_file)

    extracted_text = extract_text(uploaded_file)

    if not extracted_text.strip():

        raise ValueError(
            "The uploaded document contains no readable text."
        )

    return {
        "metadata": metadata,
        "extracted_text": extracted_text,
        "character_count": len(extracted_text),
        "word_count": len(extracted_text.split()),
        "status": "Successfully processed"
    }
