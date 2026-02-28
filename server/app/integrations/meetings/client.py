"""
Meeting integration — parse meeting notes and transcripts.

Extracts structured data from meeting content.
"""

import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def parse_meeting_notes(
    content: str,
    title: Optional[str] = None,
    participants: Optional[List[str]] = None,
    meeting_date: Optional[str] = None,
) -> Dict[str, Any]:
    """Parse meeting notes/transcript into structured data.

    Extracts: summary sections, action items, decisions, attendees.
    """
    lines = content.split("\n")

    result: Dict[str, Any] = {
        "title": title or _extract_title(lines),
        "date": meeting_date or datetime.now().strftime("%Y-%m-%d"),
        "participants": participants or _extract_participants(content),
        "sections": _extract_sections(lines),
        "action_items": _extract_action_items(content),
        "decisions": _extract_decisions(content),
        "raw_content": content,
    }

    return result


def _extract_title(lines: List[str]) -> str:
    """Extract title from first heading or first non-empty line."""
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
        if stripped:
            return stripped[:100]
    return "Untitled Meeting"


def _extract_participants(content: str) -> List[str]:
    """Extract participant names from content."""
    participants = set()

    # Pattern: "Attendees: Name1, Name2, ..."
    attendees_match = re.search(
        r"(?:attendees|participants|present|members)[\s:]+(.+?)(?:\n|$)",
        content,
        re.IGNORECASE,
    )
    if attendees_match:
        names = attendees_match.group(1)
        for name in re.split(r"[,;]", names):
            name = name.strip().strip("-•*")
            if name and len(name) > 1:
                participants.add(name)

    # Pattern: "Name:" at start of line (speaker turns)
    for match in re.finditer(r"^([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)?):", content, re.MULTILINE):
        name = match.group(1).strip()
        if len(name) > 1 and len(name) < 50:
            participants.add(name)

    return sorted(participants)


def _extract_sections(lines: List[str]) -> List[Dict]:
    """Extract sections from markdown headings."""
    sections = []
    current_section = {"heading": "Introduction", "content": []}

    for line in lines:
        if line.strip().startswith("#"):
            if current_section["content"]:
                current_section["content"] = "\n".join(current_section["content"])
                sections.append(current_section)
            current_section = {
                "heading": line.strip().lstrip("#").strip(),
                "content": [],
            }
        else:
            current_section["content"].append(line)

    if current_section["content"]:
        current_section["content"] = "\n".join(current_section["content"])
        sections.append(current_section)

    return sections


def _extract_action_items(content: str) -> List[Dict]:
    """Extract action items from meeting notes."""
    items = []

    patterns = [
        r"(?:action item|todo|task|AI)[:\s]+(.+?)(?:\n|$)",
        r"(?:- \[[ x]\])\s+(.+?)(?:\n|$)",
        r"(?:@\w+)\s+(?:will|should|to)\s+(.+?)(?:\n|$)",
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, content, re.IGNORECASE):
            text = match.group(1).strip()
            if text and len(text) > 5:
                # Try to extract assignee
                assignee_match = re.search(r"@(\w+)", text)
                items.append({
                    "text": text,
                    "assignee": assignee_match.group(1) if assignee_match else None,
                })

    return items


def _extract_decisions(content: str) -> List[str]:
    """Extract decisions from meeting notes."""
    decisions = []

    patterns = [
        r"(?:decision|decided|agreed|resolved)[:\s]+(.+?)(?:\n|$)",
        r"(?:we will|we agreed to|the team will)\s+(.+?)(?:\n|$)",
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, content, re.IGNORECASE):
            text = match.group(1).strip()
            if text and len(text) > 5:
                decisions.append(text)

    return decisions
