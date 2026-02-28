"""
Test configuration and fixtures.
"""

import os
import sys
import tempfile
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Ensure server app is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Override storage path for tests
os.environ["STORAGE_PATH"] = str(Path(tempfile.mkdtemp()) / "test_storage")
os.environ["INFERENCE_PROVIDER"] = "ollama"
os.environ["LOG_LEVEL"] = "WARNING"


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp:
        yield Path(tmp)


@pytest.fixture
def sample_text():
    """Sample document text for testing."""
    return (
        "# Project Meeting Notes\n\n"
        "Date: 2025-01-15\n\n"
        "## Attendees\n"
        "- Alice Johnson\n"
        "- Bob Smith\n"
        "- Carol Williams\n\n"
        "## Discussion\n\n"
        "The team discussed the new feature roadmap for Q1. "
        "Alice presented the architecture proposal for the data pipeline. "
        "Bob raised concerns about the timeline.\n\n"
        "## Action Items\n\n"
        "- [ ] Alice to finalize the architecture document by Jan 20\n"
        "- [ ] Bob to review the infrastructure costs\n"
        "- [ ] Carol to set up the CI/CD pipeline\n\n"
        "## Decisions\n\n"
        "Decision: We will use Python for the backend service.\n"
        "Decision: Sprint cycles will be reduced to 1 week.\n"
    )


@pytest.fixture
def sample_email():
    """Sample email data for testing."""
    return {
        "id": "msg_test_001",
        "thread_id": "thread_001",
        "subject": "Q1 Planning Update",
        "from": "alice@example.com",
        "to": "team@example.com",
        "date": "2025-01-15",
        "body": "Hi team, please review the attached planning document.",
        "snippet": "Hi team, please review...",
        "labels": ["INBOX", "IMPORTANT"],
        "attachments": [],
    }
