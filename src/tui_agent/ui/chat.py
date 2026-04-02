"""Chat message display widget."""

from __future__ import annotations

from typing import Any

from textual.containers import VerticalScroll
from textual.widgets import Static
from rich.markdown import Markdown as RichMarkdown
from rich.text import Text


class MessageWidget(Static):
    """A single chat message (user, assistant, or tool output)."""

    DEFAULT_CSS = """
    MessageWidget {
        height: auto;
        margin: 0 0 1 0;
        padding: 0 1;
    }
    """

    def __init__(
        self,
        content: str,
        role: str = "assistant",
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        css_class = f"message message-{role}"
        if classes:
            css_class = f"{css_class} {classes}"
        super().__init__(name=name, id=id, classes=css_class)
        self._content = content
        self._role = role

    def render(self) -> Text | RichMarkdown | str:
        """Render the message content."""
        if self._role == "user":
            text = Text()
            text.append("You: ", style="bold cyan")
            text.append(self._content)
            return text
        elif self._role == "assistant":
            if self._content:
                try:
                    return RichMarkdown(self._content)
                except Exception:
                    return self._content
            return ""
        elif self._role == "tool":
            text = Text()
            text.append("Tool: ", style="bold magenta")
            text.append(self._content, style="dim")
            return text
        elif self._role == "error":
            text = Text()
            text.append("Error: ", style="bold red")
            text.append(self._content, style="red")
            return text
        return self._content or ""

    def update_content(self, content: str) -> None:
        """Update the message content."""
        self._content = content
        self.refresh()

    def append_content(self, chunk: Any) -> None:
        """Append a chunk to the content (for streaming)."""
        if isinstance(chunk, str):
            self._content += chunk
        elif isinstance(chunk, list):
            for item in chunk:
                if isinstance(item, dict):
                    self._content += item.get("text", str(item))
                else:
                    self._content += str(item)
        else:
            self._content += str(chunk)
        self.refresh()


class ToolCallWidget(Static):
    """A collapsible widget showing tool call details."""

    DEFAULT_CSS = """
    ToolCallWidget {
        height: auto;
        margin: 0 0 0 2;
        padding: 0 1;
    }
    """

    def __init__(
        self,
        tool_name: str,
        tool_input: str = "",
        tool_output: str = "",
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes or "message-tool")
        self._tool_name = tool_name
        self._tool_input = tool_input
        self._tool_output = tool_output
        self._expanded = False

    def render(self) -> Text:
        """Render the tool call display."""
        text = Text()
        arrow = "v" if self._expanded else ">"
        text.append(f"{arrow} ", style="bold")
        text.append(f"[tool] {self._tool_name}", style="bold magenta")

        if self._expanded:
            if self._tool_input:
                text.append(f"\n  Input: ", style="dim")
                inp = self._tool_input[:500]
                if len(self._tool_input) > 500:
                    inp += "..."
                text.append(inp, style="dim")
            if self._tool_output:
                text.append(f"\n  Output: ", style="dim")
                out = self._tool_output[:1000]
                if len(self._tool_output) > 1000:
                    out += "..."
                text.append(out, style="dim")
        elif self._tool_output:
            preview = self._tool_output[:100].replace("\n", " ")
            if len(self._tool_output) > 100:
                preview += "..."
            text.append(f" -> {preview}", style="dim")

        return text

    def set_output(self, output: str) -> None:
        """Set the tool output after execution."""
        self._tool_output = output
        self.refresh()

    def on_click(self) -> None:
        """Toggle expanded state on click."""
        self._expanded = not self._expanded
        self.refresh()


class ChatDisplay(VerticalScroll):
    """Scrollable chat message history container."""

    DEFAULT_CSS = """
    ChatDisplay {
        height: 1fr;
        padding: 0 1;
    }
    """

    def add_user_message(self, content: str) -> MessageWidget:
        """Add a user message to the chat."""
        widget = MessageWidget(content, role="user")
        self.mount(widget)
        self.scroll_end(animate=False)
        return widget

    def add_assistant_message(self, content: str = "") -> MessageWidget:
        """Add an assistant message to the chat."""
        widget = MessageWidget(content or " ", role="assistant")
        self.mount(widget)
        self.scroll_end(animate=False)
        return widget

    def add_tool_call(
        self, tool_name: str, tool_input: str = ""
    ) -> ToolCallWidget:
        """Add a tool call display to the chat."""
        widget = ToolCallWidget(tool_name, tool_input=tool_input)
        self.mount(widget)
        self.scroll_end(animate=False)
        return widget

    def add_error(self, content: str) -> MessageWidget:
        """Add an error message to the chat."""
        widget = MessageWidget(content, role="error")
        self.mount(widget)
        self.scroll_end(animate=False)
        return widget

    def clear_messages(self) -> None:
        """Remove all messages from the chat display."""
        for child in list(self.children):
            child.remove()
