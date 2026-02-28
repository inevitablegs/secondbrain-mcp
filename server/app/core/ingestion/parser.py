"""
Text parser — extracts structured sections from raw text.

Parses markdown headings into a section tree, identifies tables,
code blocks, and other structural elements.
"""

import re
import logging
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class Section:
    """A parsed section from a document."""
    heading: str
    level: int
    content: str
    start_line: int
    end_line: int
    children: List["Section"] = field(default_factory=list)
    section_path: str = ""


@dataclass
class ParsedDocument:
    """Result of parsing a document."""
    title: str
    sections: List[Section]
    raw_text: str
    total_lines: int
    has_tables: bool = False
    has_code_blocks: bool = False


def parse_markdown(text: str) -> ParsedDocument:
    """Parse markdown text into a structured document with sections."""
    if text is None:
        text = ""
    if text == "":
        return ParsedDocument(
            title="Untitled",
            sections=[],
            raw_text="",
            total_lines=0,
            has_tables=False,
            has_code_blocks=False,
        )

    lines = text.split("\n")
    sections: List[Section] = []
    current_section: Optional[Section] = None
    title = ""
    has_tables = False
    has_code_blocks = False

    heading_pattern = re.compile(r"^(#{1,6})\s+(.+)$")
    table_pattern = re.compile(r"^\|.*\|$")
    code_block_pattern = re.compile(r"^```")

    content_lines: List[str] = []
    in_code_block = False

    for i, line in enumerate(lines):
        # Track code blocks
        if code_block_pattern.match(line):
            in_code_block = not in_code_block
            has_code_blocks = True
            content_lines.append(line)
            continue

        if in_code_block:
            content_lines.append(line)
            continue

        # Track tables
        if table_pattern.match(line):
            has_tables = True

        # Check for heading
        heading_match = heading_pattern.match(line)
        if heading_match:
            # Save previous section
            if current_section is not None:
                current_section.content = "\n".join(content_lines).strip()
                current_section.end_line = i
                sections.append(current_section)
                content_lines = []

            level = len(heading_match.group(1))
            heading = heading_match.group(2).strip()

            if not title and level == 1:
                title = heading

            # Build section path
            path_parts = []
            for s in reversed(sections):
                if s.level < level:
                    path_parts = s.section_path.split(" > ") if s.section_path else []
                    break
            path_parts.append(heading)
            section_path = " > ".join(path_parts)

            current_section = Section(
                heading=heading,
                level=level,
                content="",
                start_line=i,
                end_line=i,
                section_path=section_path,
            )
        else:
            content_lines.append(line)

    # Save last section
    if current_section is not None:
        current_section.content = "\n".join(content_lines).strip()
        current_section.end_line = len(lines)
        sections.append(current_section)
    elif content_lines:
        # No headings found — treat as single section
        sections.append(Section(
            heading="Content",
            level=1,
            content="\n".join(content_lines).strip(),
            start_line=0,
            end_line=len(lines),
            section_path="Content",
        ))

    if not title:
        title = sections[0].heading if sections else "Untitled"

    return ParsedDocument(
        title=title,
        sections=sections,
        raw_text=text,
        total_lines=len(lines),
        has_tables=has_tables,
        has_code_blocks=has_code_blocks,
    )
