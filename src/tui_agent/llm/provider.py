"""Base provider abstraction for LLM backends."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    Each provider knows how to construct a LangChain ChatModel
    for its specific backend.
    """

    name: str = "base"

    @abstractmethod
    def create_chat_model(
        self,
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 8192,
        streaming: bool = True,
        callbacks: list[BaseCallbackHandler] | None = None,
        **kwargs: Any,
    ) -> BaseChatModel:
        """Create and return a LangChain ChatModel instance.

        Args:
            model: Model identifier string.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            streaming: Whether to enable streaming.
            callbacks: Callback handlers for streaming events.
            **kwargs: Additional provider-specific arguments.

        Returns:
            A configured BaseChatModel instance.
        """
        ...

    @abstractmethod
    def list_models(self) -> list[str]:
        """Return a list of available model identifiers.

        Returns:
            List of model name strings.
        """
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check whether this provider is available (e.g., API key is set).

        Returns:
            True if the provider can be used.
        """
        ...
