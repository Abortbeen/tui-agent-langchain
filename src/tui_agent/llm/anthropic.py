"""Anthropic/Claude LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class AnthropicProvider(LLMProvider):
    """Provider for Anthropic Claude models."""

    name = "anthropic"

    MODELS = [
        "claude-sonnet-4-20250514",
        "claude-3-5-sonnet-20241022",
        "claude-3-opus-20240229",
        "claude-3-haiku-20240307",
    ]

    def create_chat_model(
        self,
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 8192,
        streaming: bool = True,
        callbacks: list[BaseCallbackHandler] | None = None,
        **kwargs: Any,
    ) -> BaseChatModel:
        """Create an Anthropic ChatModel."""
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            streaming=streaming,
            callbacks=callbacks or [],
            api_key=os.environ.get("ANTHROPIC_API_KEY"),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        """Return available Anthropic models."""
        return self.MODELS.copy()

    def is_available(self) -> bool:
        """Check if ANTHROPIC_API_KEY is set."""
        return bool(os.environ.get("ANTHROPIC_API_KEY"))
