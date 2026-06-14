from pathlib import Path

import docx2txt
from pptx import Presentation
from pypdf import PdfReader


def extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    temp_path = Path("storage/uploads") / filename
    temp_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path.write_bytes(data)

    if suffix == ".pdf":
        return _read_pdf(temp_path)
    if suffix in {".ppt", ".pptx"}:
        return _read_pptx(temp_path)
    if suffix in {".doc", ".docx"}:
        return docx2txt.process(str(temp_path)) or ""
    if suffix in {".txt", ".md", ".csv"}:
        return data.decode("utf-8", errors="ignore")
    if suffix in {".xls", ".xlsx"}:
        return f"Spreadsheet uploaded: {filename}. Use the Excel export and financial review workflow for detailed tabular analysis."
    return data.decode("utf-8", errors="ignore")


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _read_pptx(path: Path) -> str:
    presentation = Presentation(str(path))
    text: list[str] = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text.append(shape.text)
    return "\n".join(text)
