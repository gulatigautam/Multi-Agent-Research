from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def search_results(query: str, max_results: int = 5) -> list[dict]:
    """Return raw Tavily results as dicts with title, url and content."""
    return tavily.search(query=query, max_results=max_results)["results"]


@tool
def web_search(query: str) -> str:
    """search the web"""

    out = []

    for r in search_results(query):
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n----\n".join(out)


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# Tags that never carry readable page content.
NOISE_TAGS = [
    "script", "style", "noscript", "iframe", "svg", "form",
    "nav", "header", "footer", "aside", "button", "input",
]

@tool
def scrape_url(url: str, max_chars: int = 5000) -> str:
    """Fetch a web page and return its title and main readable text.

    Use this after web_search to read the full content of a result URL.

    Args:
        url: The full http(s) URL of the page to scrape.
        max_chars: Maximum number of characters of text to return.
    """
    if not url.startswith(("http://", "https://")):
        return f"Error: invalid URL '{url}'. It must start with http:// or https://."

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        return f"Error fetching {url}: {e}"

    content_type = resp.headers.get("Content-Type", "")
    if "html" not in content_type:
        return f"Error: {url} returned non-HTML content ({content_type or 'unknown'})."

    # Pass raw bytes so BeautifulSoup detects the real encoding from the page.
    soup = BeautifulSoup(resp.content, "lxml")

    title = soup.title.get_text(strip=True) if soup.title else "No title"

    for tag in soup(NOISE_TAGS):
        tag.decompose()
    for tag in soup.find_all(attrs={"role": ["navigation", "banner", "contentinfo", "search"]}):
        tag.decompose()

    # Prefer the page's main content container, falling back to <body>.
    root = soup.find("article") or soup.find("main") or soup.body or soup

    blocks = []
    for el in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "pre", "blockquote"]):
        # Skip elements nested in another collected block to avoid duplicate text.
        if el.find_parent(["p", "li", "blockquote"]):
            continue
        text = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if len(text) < 3:
            continue
        if el.name.startswith("h"):
            text = f"\n## {text}"
        blocks.append(text)

    text = "\n".join(blocks) if blocks else re.sub(r"\s+", " ", root.get_text(" ", strip=True))

    if not text.strip():
        return f"Title: {title}\nURL: {url}\n\nNo readable text found (the page may need JavaScript)."

    if len(text) > max_chars:
        text = text[:max_chars].rsplit(" ", 1)[0] + " ...[truncated]"

    return f"Title: {title}\nURL: {url}\n\n{text.strip()}"



