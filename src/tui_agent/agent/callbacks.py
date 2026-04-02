"""Streaming callbacks for real-time TUI updates."""

from __future__ import annotations

import queue
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult


@dataclass
class StreamEvent:
    """A streaming event to be consumed by the TUI."""

    event_type: str  # "token", "tool_start", "tool_end", "error", "complete", "usage"
    content: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class TUIStreamingCallback(BaseCallbackHandler):
    """Synchronous callback handler that pushes streaming events to the TUI.

    Events are placed onto a thread-safe queue.Queue so both sync and async
    consumers can use them without needing a running asyncio event loop.
    """

    def __init__(self) -> None:
        super().__init__()
        self.queue: queue.Queue[StreamEvent] = queue.Queue()
        self.total_input_tokens: int = 0
        self.total_output_tokens: int = 0

    def _to_str(self, value: Any) -> str:
        """Safely convert any value to a string."""
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            # Anthropic sends content blocks as lists of dicts with 'text' keys
            parts = []
            for item in value:
                if isinstance(item, dict):
                    parts.append(item.get("text", str(item)))
                elif isinstance(item, str):
                    parts.append(item)
                else:
                    text = getattr(item, "text", None)
                    if text:
                        parts.append(str(text))
                    else:
                        parts.append(str(item))
            return "".join(parts)
        if hasattr(value, "content"):
            return self._to_str(value.content)
        return str(value) if value else ""

    def on_llm_new_token(
        self,
        token: Any,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when the LLM produces a new token."""
        text = self._to_str(token)
        if text:
            self.queue.put(StreamEvent(event_type="token", content=text))

    def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when the LLM finishes generating."""
        # Extract token usage if available
        if response.llm_output:
            usage = response.llm_output.get("token_usage", {})
            if usage:
                self.total_input_tokens += usage.get("prompt_tokens", 0)
                self.total_output_tokens += usage.get("completion_tokens", 0)
                self.queue.put(
                    StreamEvent(
                        event_type="usage",
                        metadata={
                            "input_tokens": usage.get("prompt_tokens", 0),
                            "output_tokens": usage.get("completion_tokens", 0),
                        },
                    )
                )

    def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when the LLM errors."""
        self.queue.put(
            StreamEvent(event_type="error", content=f"LLM Error: {error}")
        )

    def on_tool_start(
        self,
        serialized: dict[str, Any],
        input_str: str,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        inputs: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when a tool starts executing."""
        tool_name = serialized.get("name", "unknown")
        self.queue.put(
            StreamEvent(
                event_type="tool_start",
                content=tool_name,
                metadata={"input": input_str, "inputs": inputs or {}},
            )
        )

    def on_tool_end(
        self,
        output: Any,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when a tool finishes executing."""
        text = self._to_str(output)
        display_output = text if len(text) <= 2000 else text[:2000] + "\n... (truncated)"
        self.queue.put(
            StreamEvent(event_type="tool_end", content=display_output)
        )

    def on_tool_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: UUID | None = None,
        **kwargs: Any,
    ) -> None:
        """Called when a tool errors."""
        self.queue.put(
            StreamEvent(event_type="error", content=f"Tool Error: {error}")
        )

    def get_usage(self) -> dict[str, int]:
        """Return cumulative token usage."""
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
        }
