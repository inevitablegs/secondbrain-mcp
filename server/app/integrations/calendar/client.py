"""
Calendar integration — Google Calendar API client.

Reads calendar events for daily briefing and meeting ingestion.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


def _get_calendar_service():
    """Build Google Calendar API service."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    token_path = settings.STORAGE_PATH / "token.json"

    if not token_path.exists():
        raise FileNotFoundError(
            "token.json not found. Run email ingestion first to authenticate."
        )

    SCOPES = [
        "https://www.googleapis.com/auth/calendar.readonly",
        "https://www.googleapis.com/auth/gmail.readonly",
    ]
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return build("calendar", "v3", credentials=creds)


def fetch_events(
    days_ahead: int = 7,
    max_results: int = 50,
    calendar_id: str = "primary",
) -> List[Dict[str, Any]]:
    """Fetch upcoming calendar events."""
    try:
        service = _get_calendar_service()
    except Exception as e:
        logger.warning("Calendar service unavailable: %s", e)
        return []

    now = datetime.now(timezone.utc)
    time_max = now + timedelta(days=days_ahead)

    events_result = service.events().list(
        calendarId=calendar_id,
        timeMin=now.isoformat(),
        timeMax=time_max.isoformat(),
        maxResults=max_results,
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    events = []
    for event in events_result.get("items", []):
        events.append({
            "id": event.get("id", ""),
            "summary": event.get("summary", "No Title"),
            "description": event.get("description", ""),
            "start": event.get("start", {}).get("dateTime", event.get("start", {}).get("date", "")),
            "end": event.get("end", {}).get("dateTime", event.get("end", {}).get("date", "")),
            "location": event.get("location", ""),
            "attendees": [
                a.get("email", "") for a in event.get("attendees", [])
            ],
            "organizer": event.get("organizer", {}).get("email", ""),
            "status": event.get("status", ""),
            "html_link": event.get("htmlLink", ""),
        })

    logger.info("Fetched %d calendar events", len(events))
    return events


def fetch_today_events(calendar_id: str = "primary") -> List[Dict[str, Any]]:
    """Fetch just today's events."""
    return fetch_events(days_ahead=1, calendar_id=calendar_id)
