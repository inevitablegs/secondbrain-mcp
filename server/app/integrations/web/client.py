"""
Web scraping integration — fetch and parse web content.

Reference: amd-hackathon/ingestion/loader.py for URL loading.
"""

import logging
from typing import Any, Dict, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def scrape_url(url: str, extract_links: bool = False) -> Dict[str, Any]:
    """Scrape a web page and extract content.

    Reference: amd-hackathon core/ingestion/loader.py load_url()
    """
    import httpx
    from bs4 import BeautifulSoup

    parsed = urlparse(url)
    if not parsed.scheme:
        url = f"https://{url}"

    response = httpx.get(url, timeout=30, follow_redirects=True)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove scripts, styles, navs
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    title = ""
    if soup.title:
        title = soup.title.get_text(strip=True)

    # Extract main content
    main = soup.find("main") or soup.find("article") or soup.body
    text = main.get_text(separator="\n", strip=True) if main else soup.get_text(separator="\n", strip=True)

    result: Dict[str, Any] = {
        "url": url,
        "title": title,
        "content": text,
        "content_length": len(text),
    }

    if extract_links:
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            link_text = a.get_text(strip=True)
            if href.startswith("http"):
                links.append({"url": href, "text": link_text})
        result["links"] = links[:50]

    logger.info("Scraped %s — %d chars", url, len(text))
    return result


def scrape_multiple(urls: list, extract_links: bool = False) -> list:
    """Scrape multiple URLs."""
    results = []
    for url in urls:
        try:
            results.append(scrape_url(url, extract_links=extract_links))
        except Exception as e:
            logger.warning("Failed to scrape %s: %s", url, e)
            results.append({"url": url, "error": str(e)})
    return results
