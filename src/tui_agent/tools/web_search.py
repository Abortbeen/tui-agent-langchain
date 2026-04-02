"""Web search tool."""

from __future__ import annotations

from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class WebSearchInput(BaseModel):
    """Input schema for the WebSearch tool."""

    query: str = Field(description="The search query.")
    max_results: int = Field(default=5, description="Maximum number of results to return.")


class WebSearchTool(BaseTool):
    """Search the web and return results.

    Uses a simple HTTP-based search approach. For production use,
    configure a proper search API (Google, Bing, etc.).
    """

    name: str = "web_search"
    description: str = (
        "Search the web for information. Returns a list of results with titles, "
        "URLs, and snippets. Useful for finding documentation, solutions to errors, "
        "or current information."
    )
    args_schema: Type[BaseModel] = WebSearchInput

    def _run(self, query: str, max_results: int = 5) -> str:
        """Perform a web search.

        Args:
            query: Search query string.
            max_results: Maximum results to return.

        Returns:
            Formatted search results or error message.
        """
        try:
            import httpx
        except ImportError:
            return "Error: httpx is required for web search."

        # Use DuckDuckGo HTML search (no API key required)
        try:
            with httpx.Client(follow_redirects=True, timeout=15.0) as client:
                response = client.get(
                    "https://html.duckduckgo.com/html/",
                    params={"q": query},
                    headers={
                        "User-Agent": "TUI-Agent/0.1 (coding-assistant)",
                    },
                )
                response.raise_for_status()

            return self._parse_ddg_html(response.text, max_results)

        except Exception as e:
            return f"Search error: {e}. Try using web_fetch with a direct URL instead."

    def _parse_ddg_html(self, html: str, max_results: int) -> str:
        """Parse DuckDuckGo HTML results into a readable format."""
        import re

        results: list[str] = []

        # Extract result blocks
        result_blocks = re.findall(
            r'class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?'
            r'class="result__snippet"[^>]*>(.*?)</div>',
            html,
            re.DOTALL,
        )

        for i, (url, title, snippet) in enumerate(result_blocks[:max_results]):
            # Clean HTML from title and snippet
            title_clean = re.sub(r"<[^>]+>", "", title).strip()
            snippet_clean = re.sub(r"<[^>]+>", "", snippet).strip()

            # DuckDuckGo wraps URLs in a redirect
            if "/l/?uddg=" in url:
                import urllib.parse
                parsed = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                url = parsed.get("uddg", [url])[0]

            results.append(f"{i + 1}. {title_clean}\n   URL: {url}\n   {snippet_clean}")

        if not results:
            return "No search results found. Try a different query or use web_fetch with a direct URL."

        return "\n\n".join(results)

    async def _arun(self, query: str, max_results: int = 5) -> str:
        """Async version delegates to sync implementation."""
        return self._run(query, max_results)
