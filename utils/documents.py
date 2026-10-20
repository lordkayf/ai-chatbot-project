
from pypdf import PdfReader


def extract_text(uploaded_file):
    """Extract text from an uploaded PDF or TXT file."""

    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]
        text = "\n".join(pages)

    elif filename.endswith(".txt"):
        text = uploaded_file.getvalue().decode(
            "utf-8", errors="replace"
        )

    else:
        raise ValueError("Upload a PDF or TXT file.")

    if not text.strip():
        raise ValueError(
            "No readable text found in this document."
        )

    return text


def split_text(text, chunk_size=800, overlap=120):
    """Split text into overlapping character chunks."""

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
