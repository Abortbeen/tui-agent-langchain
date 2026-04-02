"""Status bar widget showing model, tokens, cost, and working directory."""

from __future__ import annotations

from textual.widgets import Static
from rich.text import Text


class StatusBar(Static):
    """Bottom status bar displaying current state.

    Shows: model name | token usage | cost | working directory | status
    """

    DEFAULT_CSS = """
    StatusBar {
        dock: bottom;
        height: 1;
        background: #2a2e3f;
        color: #c0caf5;
        padding: 0 1;
    }
    """

    def __init__(
        self,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__("Initializing...", name=name, id=id, classes=classes)
        self._model: str = ""
        self._provider: str = ""
        self._input_tokens: int = 0
        self._output_tokens: int = 0
        self._cost: float = 0.0
        self._cwd: str = ""
        self._status: str = "Ready"

    def on_mount(self) -> None:
        """Initial render."""
        self._refresh_display()

    def _build_text(self) -> Text:
        """Build the status bar text."""
        text = Text()

        # Model
        text.append(" Model: ", style="bold")
        model_display = f"{self._provider}:{self._model}" if self._provider else "not set"
        text.append(model_display, style="bold cyan")

        # Separator
        text.append("  |  ", style="dim")

        # Tokens
        text.append("Tokens: ", style="bold")
        total_tokens = self._input_tokens + self._output_tokens
        if total_tokens > 1_000_000:
            text.append(f"{total_tokens / 1_000_000:.1f}M", style="yellow")
        elif total_tokens > 1_000:
            text.append(f"{total_tokens / 1_000:.1f}K", style="yellow")
        else:
            text.append(f"{total_tokens}", style="yellow")

        # Separator
        text.append("  |  ", style="dim")

        # Cost
        text.append("Cost: ", style="bold")
        text.append(f"${self._cost:.4f}", style="green")

        # Separator
        text.append("  |  ", style="dim")

        # Working directory
        text.append("Dir: ", style="bold")
        cwd_display = self._cwd
        if len(cwd_display) > 30:
            cwd_display = "..." + cwd_display[-27:]
        text.append(cwd_display, style="dim")

        # Separator
        text.append("  |  ", style="dim")

        # Status
        status_style = "green" if self._status == "Ready" else "yellow"
        text.append(self._status, style=status_style)

        return text

    def _refresh_display(self) -> None:
        """Refresh the status bar display."""
        self.update(self._build_text())

    def set_model(self, provider: str, model: str) -> None:
        """Update the displayed model."""
        self._provider = provider
        self._model = model
        self._refresh_display()

    def set_tokens(self, input_tokens: int, output_tokens: int) -> None:
        """Update token counts."""
        self._input_tokens = input_tokens
        self._output_tokens = output_tokens
        self._refresh_display()

    def set_cost(self, cost: float) -> None:
        """Update the cost display."""
        self._cost = cost
        self._refresh_display()

    def set_cwd(self, cwd: str) -> None:
        """Update the working directory display."""
        self._cwd = cwd
        self._refresh_display()

    def set_status(self, status: str) -> None:
        """Update the status text."""
        self._status = status
        self._refresh_display()
