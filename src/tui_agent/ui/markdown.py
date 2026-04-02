"""Markdown rendering widget."""

from __future__ import annotations

from textual.widgets import Static
from rich.markdown import Markdown as RichMarkdown
from rich.syntax import Syntax


class MarkdownDisplay(Static):
    """A widget that renders markdown content using Rich.

    Supports syntax-highlighted code blocks, headers, lists,
    bold/italic text, and links.
    """

    DEFAULT_CSS = """
    MarkdownDisplay {
        height: auto;
        padding: 0;
    }
    """

    def __init__(
        self,
        content: str = "",
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(content or "", name=name, id=id, classes=classes)
        self._content = content

    def on_mount(self) -> None:
        """Render the markdown content when mounted."""
        if self._content:
            self.update_content(self._content)

    def update_content(self, content: str) -> None:
        """Update the displayed markdown content.

        Args:
            content: Markdown text to render.
        """
        self._content = content
        try:
            md = RichMarkdown(content)
            self.update(md)
        except Exception:
            # Fallback to plain text if markdown parsing fails
            self.update(content)

    def append_content(self, chunk: str) -> None:
        """Append content to the display (for streaming).

        Args:
            chunk: Text chunk to append.
        """
        self._content += chunk
        self.update_content(self._content)
