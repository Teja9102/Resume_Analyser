from PyPDF2 import PdfReader
from docx import Document
from src.utils.file_utils import get_extension


class ResumeParser:
    def parse(self, path: str) -> str:
        ext = get_extension(path)

        if ext == "pdf":
            return self._parse_pdf(path)

        if ext == "docx":
            return self._parse_docx(path)

        if ext == "txt":
            return self._parse_txt(path)

        raise ValueError("Unsupported file format. Use PDF, DOCX, or TXT.")

    def _parse_pdf(self, path: str) -> str:
        reader = PdfReader(path)
        text = []

        for page in reader.pages:
            text.append(page.extract_text() or "")

        return "\n".join(text)

    def _parse_docx(self, path: str) -> str:
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])

    def _parse_txt(self, path: str) -> str:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()