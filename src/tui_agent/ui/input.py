"""User input widget with slash command support."""

from __future__ import annotations

from textual import events
from textual.widgets import Input


class UserInput(Input):
    """Text input widget with slash command detection and history.

    Uses Textual's Input widget which fires Submitted on Enter natively.
    Does NOT handle on_input_submitted locally so the event bubbles to App.
    """

    DEFAULT_CSS = """
    UserInput {
        dock: bottom;
        height: 1;
        border: none;
        background: $surface;
    }
    UserInput:focus {
        border: none;
    }
    """

    def __init__(
        self,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(
            placeholder="Type a message or /help...",
            name=name,
            id=id,
            classes=classes,
        )
        self._history: list[str] = []
        self._history_index: int = -1

    def save_to_history(self, text: str) -> None:
        """Save text to input history (called by App after handling submit)."""
        if text:
            self._history.append(text)
            self._history_index = -1

    async def _on_key(self, event: events.Key) -> None:
        """Handle Up/Down for history navigation."""
        if event.key == "up" and not self.value:
            if self._history:
                if self._history_index == -1:
                    self._history_index = len(self._history) - 1
                elif self._history_index > 0:
                    self._history_index -= 1
                self.value = self._history[self._history_index]
                event.prevent_default()
        elif event.key == "down" and self._history_index >= 0:
            if self._history_index < len(self._history) - 1:
                self._history_index += 1
                self.value = self._history[self._history_index]
            else:
                self._history_index = -1
                self.value = ""
            event.prevent_default()

    @property
    def text(self) -> str:
        """Compatibility property."""
        return self.value
