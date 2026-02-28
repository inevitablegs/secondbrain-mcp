"""
Time utilities.
"""

from datetime import datetime, timezone
from typing import Optional


def utc_now() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(timezone.utc)


def iso_now() -> str:
    """Get current time as ISO 8601 string."""
    return utc_now().isoformat()


def parse_iso(iso_string: str) -> Optional[datetime]:
    """Parse an ISO 8601 datetime string."""
    try:
        return datetime.fromisoformat(iso_string)
    except (ValueError, TypeError):
        return None


def human_readable_delta(dt: datetime) -> str:
    """Convert datetime to human-readable relative time."""
    now = utc_now()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    delta = now - dt
    seconds = int(delta.total_seconds())

    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m ago"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h ago"
    elif seconds < 604800:
        days = seconds // 86400
        return f"{days}d ago"
    else:
        return dt.strftime("%Y-%m-%d")


def today_str() -> str:
    """Get today's date as YYYY-MM-DD string."""
    return utc_now().strftime("%Y-%m-%d")
