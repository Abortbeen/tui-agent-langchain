"""URL content fetching tool."""

from __future__ import annotations

import re
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class WebFetchInput(BaseModel):
    """Input schema for the WebFetch tool."""

    url: str = Field(description="The URL to fetch content from.")
    max_length: int = Field(
        default=50000,
        description="Maximum characters of content to return.",
    )


class WebFetchTool(BaseTool):
    """Fetch content from a URL and return it as text.

    Strips HTML tags for a cleaner text representation. Useful for
    reading documentation, API responses, or web page content.
    """

    name: str = "web_fetch"
    description: str = (
        "Fetch the content of a URL and return it as text. "
        "HTML is stripped to plain text. Useful for reading documentation, "
        "GitHub issues, Stack Overflow answers, etc."
    )
    args_schema: Type[BaseModel] = WebFetchInput

    def _strip_html(self, html: str) -> str:
        """Strip HTML tags and decode entities for plain text."""
        # Remove script and style elements
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        text = re.sub(r"<[^>]+>", " ", text)
        # Decode common HTML entities
        replacements = {
            "&amp;": "&", "&lt;": "<", "&gt;": ">",
            "&quot;": '"', "&#39;": "'", "&nbsp;": " ",
        }
        for entity, char in replacements.items():
            text = text.replace(entity, char)
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"\n\s*\n", "\n\n", text)
        return text.strip()

    def _run(self, url: str, max_length: int = 50000) -> str:
        """Fetch content from a URL.

        Args:
            url: The URL to fetch.
            max_length: Max characters to return.

        Returns:
            The fetched text content or error message.
        """
        try:
            import httpx
        except ImportError:
            return "Error: httpx is required for web fetching. Install with: pip install httpx"

        try:
            with httpx.Client(follow_redirects=True, timeout=30.0) as client:
                response = client.get(
                    url,
                    headers={
                        "User-Agent": "TUI-Agent/0.1 (coding-assistant)",
                        "Accept": "text/html,application/xhtml+xml,text/plain,application/json",
                    },
                )
                response.raise_for_status()

            content_type = response.headers.get("content-type", "")
            text = response.text

            if "html" in content_type:
                text = self._strip_html(text)

            if len(text) > max_length:
                text = text[:max_length] + f"\n\n... (truncated at {max_length} characters)"

            return text

        except httpx.HTTPStatusError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.reason_phrase}"
        except httpx.ConnectError:
            return f"Error: Could not connect to {url}"
        except httpx.TimeoutException:
            return f"Error: Request to {url} timed out"
        except Exception as e:
            return f"Error fetching URL: {e}"

    async def _arun(self, url: str, max_length: int = 50000) -> str:
        """Fetch content from a URL asynchronously."""
        try:
            import httpx
        except ImportError:
            return "Error: httpx is required for web fetching."

        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
                response = await client.get(
                    url,
                    headers={
                        "User-Agent": "TUI-Agent/0.1 (coding-assistant)",
                        "Accept": "text/html,application/xhtml+xml,text/plain,application/json",
                    },
                )
                response.raise_for_status()

            content_type = response.headers.get("content-type", "")
            text = response.text

            if "html" in content_type:
                text = self._strip_html(text)

            if len(text) > max_length:
                text = text[:max_length] + f"\n\n... (truncated at {max_length} characters)"

            return text

        except httpx.HTTPStatusError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.reason_phrase}"
        except httpx.ConnectError:
            return f"Error: Could not connect to {url}"
        except httpx.TimeoutException:
            return f"Error: Request to {url} timed out"
        except Exception as e:
            return f"Error fetching URL: {e}"
