"""
Email integration — Gmail API OAuth2 client.

Reference: amd-hackathon/email_ingestion/fetcher.py for Gmail API patterns.
"""

import base64
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


def _get_gmail_service():
    """Build Gmail API service with OAuth2 credentials.

    Reference: amd-hackathon/email_ingestion/fetcher.py build_gmail_service()
    """
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

    creds = None
    token_path = settings.STORAGE_PATH / "token.json"
    creds_path = settings.STORAGE_PATH / "credentials.json"

    # Also check project root
    if not creds_path.exists():
        creds_path = Path(settings.PROJECT_ROOT) / "credentials.json"

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not creds_path.exists():
                raise FileNotFoundError(
                    f"credentials.json not found at {creds_path}. "
                    "Download from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as f:
            f.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def fetch_emails(
    max_results: int = 20,
    query: str = "is:unread",
    label_ids: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Fetch emails from Gmail.

    Reference: amd-hackathon/email_ingestion/fetcher.py fetch_emails()
    """
    if label_ids is None:
        label_ids = ["INBOX"]

    service = _get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        q=query,
        labelIds=label_ids,
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for msg_ref in messages:
        try:
            msg = service.users().messages().get(
                userId="me", id=msg_ref["id"], format="full"
            ).execute()
            emails.append(_parse_email(msg))
        except Exception as e:
            logger.warning("Failed to fetch email %s: %s", msg_ref["id"], e)

    logger.info("Fetched %d emails", len(emails))
    return emails


def _parse_email(msg: Dict) -> Dict[str, Any]:
    """Parse a Gmail API message into structured data.

    Reference: amd-hackathon/email_ingestion/fetcher.py
    """
    headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}

    body = _extract_body(msg.get("payload", {}))

    return {
        "id": msg.get("id", ""),
        "thread_id": msg.get("threadId", ""),
        "subject": headers.get("subject", "No Subject"),
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "cc": headers.get("cc", ""),
        "date": headers.get("date", ""),
        "body": body,
        "snippet": msg.get("snippet", ""),
        "labels": msg.get("labelIds", []),
        "attachments": _extract_attachments(msg.get("payload", {})),
    }


def _extract_body(payload: Dict) -> str:
    """Extract email body text.

    Reference: amd-hackathon/email_ingestion/fetcher.py
    """
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

    parts = payload.get("parts", [])
    for part in parts:
        mime_type = part.get("mimeType", "")
        if mime_type == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")

    # Fallback: try HTML parts
    for part in parts:
        mime_type = part.get("mimeType", "")
        if mime_type == "text/html" and part.get("body", {}).get("data"):
            html = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
            try:
                from bs4 import BeautifulSoup
                return BeautifulSoup(html, "html.parser").get_text(separator="\n")
            except ImportError:
                return html

    # Recursive multipart
    for part in parts:
        if part.get("parts"):
            return _extract_body(part)

    return ""


def _extract_attachments(payload: Dict) -> List[Dict]:
    """Extract attachment metadata."""
    attachments = []
    parts = payload.get("parts", [])

    for part in parts:
        if part.get("filename"):
            attachments.append({
                "filename": part["filename"],
                "mime_type": part.get("mimeType", ""),
                "size": part.get("body", {}).get("size", 0),
                "attachment_id": part.get("body", {}).get("attachmentId", ""),
            })
        if part.get("parts"):
            attachments.extend(_extract_attachments(part))

    return attachments
