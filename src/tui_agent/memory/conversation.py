"""Conversation history management with LangChain memory."""

from __future__ import annotations

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, BaseMessage


class ConversationManager:
    """Manages conversation history with token-aware truncation.

    Wraps LangChain's InMemoryChatMessageHistory with additional
    utilities for summarization and export.
    """

    def __init__(self, max_messages: int = 200) -> None:
        """Initialize the conversation manager.

        Args:
            max_messages: Maximum messages to keep in history.
        """
        self.history = InMemoryChatMessageHistory()
        self.max_messages = max_messages

    def add_user_message(self, content: str) -> None:
        """Add a user message to history.

        Args:
            content: The user's message text.
        """
        self.history.add_user_message(content)
        self._enforce_limit()

    def add_ai_message(self, content: str) -> None:
        """Add an AI message to history.

        Args:
            content: The AI's response text.
        """
        self.history.add_ai_message(content)
        self._enforce_limit()

    def add_system_message(self, content: str) -> None:
        """Add a system message to history.

        Args:
            content: System message text.
        """
        self.history.add_message(SystemMessage(content=content))

    def get_messages(self) -> list[BaseMessage]:
        """Return all messages in history."""
        return self.history.messages

    def get_last_n(self, n: int) -> list[BaseMessage]:
        """Return the last N messages.

        Args:
            n: Number of messages to return.

        Returns:
            List of the most recent messages.
        """
        return self.history.messages[-n:]

    def clear(self) -> None:
        """Clear all conversation history."""
        self.history.clear()

    def compact(self, keep_last_n: int = 10) -> int:
        """Compact history, keeping only recent messages.

        Args:
            keep_last_n: Number of recent messages to keep.

        Returns:
            Number of messages removed.
        """
        messages = self.history.messages
        original_count = len(messages)

        if original_count <= keep_last_n:
            return 0

        kept = messages[-keep_last_n:]
        self.history.clear()
        for msg in kept:
            self.history.add_message(msg)

        return original_count - keep_last_n

    def _enforce_limit(self) -> None:
        """Remove oldest messages if over the limit."""
        if len(self.history.messages) > self.max_messages:
            self.compact(keep_last_n=self.max_messages)

    @property
    def message_count(self) -> int:
        """Return the number of messages in history."""
        return len(self.history.messages)

    def export_text(self) -> str:
        """Export conversation history as plain text.

        Returns:
            Formatted text representation of the conversation.
        """
        lines: list[str] = []
        for msg in self.history.messages:
            if isinstance(msg, HumanMessage):
                lines.append(f"User: {msg.content}")
            elif isinstance(msg, AIMessage):
                lines.append(f"Assistant: {msg.content}")
            elif isinstance(msg, SystemMessage):
                lines.append(f"System: {msg.content}")
            else:
                lines.append(f"{msg.type}: {msg.content}")
            lines.append("")  # Blank line between messages
        return "\n".join(lines)
