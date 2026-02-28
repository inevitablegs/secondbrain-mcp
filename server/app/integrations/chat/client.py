"""
Chat/Messaging integration — Slack, Teams, Discord webhooks.

Provides unified message sending for notifications and daily briefs.
"""

import logging
from typing import Any, Dict, Optional

import httpx

logger = logging.getLogger(__name__)


async def send_slack_message(
    webhook_url: str,
    text: str,
    channel: Optional[str] = None,
    username: str = "SecondBrain",
) -> bool:
    """Send a message via Slack incoming webhook."""
    payload: Dict[str, Any] = {"text": text, "username": username}
    if channel:
        payload["channel"] = channel

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
        return True
    except Exception as e:
        logger.warning("Slack webhook failed: %s", e)
        return False


async def send_teams_message(webhook_url: str, text: str) -> bool:
    """Send a message via MS Teams incoming webhook."""
    payload = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "summary": "SecondBrain Notification",
        "text": text,
    }

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
        return True
    except Exception as e:
        logger.warning("Teams webhook failed: %s", e)
        return False


async def send_discord_message(webhook_url: str, text: str) -> bool:
    """Send a message via Discord webhook."""
    payload = {"content": text, "username": "SecondBrain"}

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
        return True
    except Exception as e:
        logger.warning("Discord webhook failed: %s", e)
        return False
