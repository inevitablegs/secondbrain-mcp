"""
Markdown converter — converts various content types to structured markdown.

Reference: amd-hackathon/email_ingestion/to_markdown.py for email conversion,
onpremdoc/detection.py for document conversion patterns.
"""

import logging
import re
from datetime import datetime
from typing import List, Optional

logger = logging.getLogger(__name__)


def to_markdown(raw_text: str, source_filename: str = "") -> str:
    """Normalize raw text content to well-structured markdown."""
    lines = []

    # Add title from filename
    if source_filename:
        name = _clean_filename(source_filename)
        lines.append(f"# {name}\n")
        lines.append(f"_Source: {source_filename} | Ingested: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n")
        lines.append("---\n")

    # If text is already markdown, return with minimal processing
    if _looks_like_markdown(raw_text):
        lines.append(raw_text)
    else:
        # Convert plain text to markdown with basic structure
        lines.append(_plain_text_to_markdown(raw_text))

    return "\n".join(lines)


def email_to_markdown(
    message_id: str,
    subject: str = "",
    from_addr: str = "",
    to_addr: str = "",
    body_text: str = "",
    body_html: str = "",
) -> str:
    """Convert an email message to expandable markdown with collapsible sections.

    Reference: amd-hackathon/email_ingestion/to_markdown.py
    """
    lines: List[str] = []

    # Title
    subject = subject or "(No Subject)"
    lines.append(f"# {subject}\n")

    # Metadata — collapsible
    meta_rows = [
        ("From", from_addr),
        ("To", to_addr),
        ("Message ID", message_id),
        ("Date", datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]
    meta_table = "\n".join(f"| {k} | {v} |" for k, v in meta_rows if v)
    meta_table = "| Field | Value |\n| --- | --- |\n" + meta_table

    lines.append("<details>\n<summary>Metadata</summary>\n")
    lines.append(meta_table)
    lines.append("\n</details>\n")

    # Body
    lines.append("## Body\n")
    if body_text:
        lines.append(body_text.strip())
    elif body_html:
        lines.append(_html_to_markdown(body_html))
    else:
        lines.append("_(No body content)_")

    lines.append("")
    return "\n".join(lines)


def meeting_to_markdown(
    title: str,
    transcript: str,
    attendees: Optional[List[str]] = None,
) -> str:
    """Convert meeting notes / transcript to structured markdown."""
    lines: List[str] = []
    lines.append(f"# Meeting: {title}\n")
    lines.append(f"_Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n")

    if attendees:
        lines.append("## Attendees\n")
        for a in attendees:
            lines.append(f"- {a}")
        lines.append("")

    lines.append("## Transcript\n")
    lines.append(transcript.strip())
    lines.append("")

    return "\n".join(lines)


def _clean_filename(name: str) -> str:
    """Extract readable title from filename."""
    # Remove extension and path
    name = name.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    name = name.rsplit(".", 1)[0]
    # Replace underscores and hyphens with spaces
    name = re.sub(r"[_-]+", " ", name)
    return name.strip().title()


def _looks_like_markdown(text: str) -> bool:
    """Check if text appears to already be markdown."""
    indicators = [
        r"^#{1,6}\s+",   # Headings
        r"^\*\*.*\*\*",  # Bold
        r"^\|.*\|",      # Tables
        r"^```",         # Code blocks
        r"^- \[[ x]\]",  # Checklists
    ]
    lines = text.split("\n")[:50]
    matches = sum(
        1 for line in lines
        if any(re.match(p, line) for p in indicators)
    )
    return matches >= 2


def _plain_text_to_markdown(text: str) -> str:
    """Convert plain text to markdown with paragraph breaks."""
    paragraphs = re.split(r"\n{2,}", text.strip())
    return "\n\n".join(p.strip() for p in paragraphs if p.strip())


def _html_to_markdown(html: str) -> str:
    """Convert HTML to markdown."""
    try:
        import html2text

        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.body_width = 0
        return h.handle(html)
    except ImportError:
        return re.sub(r"<[^>]+>", "", html)
