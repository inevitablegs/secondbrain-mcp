"""
File loader — reads documents from disk or URL into raw text.

Supports: PDF (via Docling), DOCX, TXT, Markdown, HTML.
Reference: onpremdoc/detection.py + amd-hackathon ingestion patterns.
"""

import logging
import re
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def load_file(file_path: Path) -> str:
    """Load a file from disk and return raw text content."""
    suffix = file_path.suffix.lower()

    if suffix in (".txt", ".md", ".markdown"):
        return file_path.read_text(encoding="utf-8", errors="replace")

    elif suffix == ".html":
        html = file_path.read_text(encoding="utf-8", errors="replace")
        return _html_to_text(html)

    elif suffix == ".pdf":
        return _load_pdf(file_path)

    elif suffix in (".docx", ".doc"):
        return _load_docx(file_path)

    elif suffix == ".json":
        return file_path.read_text(encoding="utf-8")

    else:
        # Attempt plain text
        logger.warning("Unknown file type %s — treating as plain text", suffix)
        return file_path.read_text(encoding="utf-8", errors="replace")


def load_url(url: str) -> str:
    """Fetch a web URL and return extracted text."""
    import httpx

    resp = httpx.get(url, timeout=30, follow_redirects=True)
    resp.raise_for_status()
    content_type = resp.headers.get("content-type", "")

    if "html" in content_type:
        return _html_to_text(resp.text)
    else:
        return resp.text


def _load_pdf(file_path: Path) -> str:
    """Load PDF using Docling (preferred) or fallback to basic extraction."""
    try:
        from docling.document_converter import DocumentConverter

        converter = DocumentConverter()
        result = converter.convert(str(file_path))
        md_text = result.document.export_to_markdown()
        logger.info("PDF loaded via Docling: %d chars", len(md_text))
        return md_text
    except ImportError:
        logger.warning("Docling not installed — falling back to basic PDF extraction")
        return _load_pdf_fallback(file_path)
    except Exception as e:
        logger.warning("Docling failed (%s) — using fallback", e)
        return _load_pdf_fallback(file_path)


def _load_pdf_fallback(file_path: Path) -> str:
    """Basic PDF text extraction using PyMuPDF or pdfplumber."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(str(file_path))
        pages = []
        for page_num, page in enumerate(doc, 1):
            text = page.get_text()
            pages.append(f"<!-- PAGE {page_num} -->\n{text}")
        return "\n\n".join(pages)
    except ImportError:
        pass

    try:
        import pdfplumber

        with pdfplumber.open(str(file_path)) as pdf:
            pages = []
            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                pages.append(f"<!-- PAGE {i} -->\n{text}")
            return "\n\n".join(pages)
    except ImportError:
        pass

    raise ImportError(
        "No PDF library available. Install docling, PyMuPDF, or pdfplumber."
    )


def _load_docx(file_path: Path) -> str:
    """Load DOCX file."""
    try:
        import docx

        doc = docx.Document(str(file_path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)
    except ImportError:
        raise ImportError("python-docx not installed. Run: pip install python-docx")


def _html_to_text(html: str) -> str:
    """Convert HTML to plain text, stripping tags."""
    try:
        import html2text

        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.body_width = 0
        return h.handle(html)
    except ImportError:
        # Fallback: strip HTML tags
        return re.sub(r"<[^>]+>", "", html).replace("&nbsp;", " ").replace("&amp;", "&")
