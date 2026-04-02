"""OpenAI/GPT LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class OpenAIProvider(LLMProvider):
    """Provider for OpenAI GPT models."""

    name = "openai"

    MODELS = [
        "gpt-4o",
        "gpt-4o-mini",
        "gpt-4-turbo",
        "o1-preview",
        "o1-mini",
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
        """Create an OpenAI ChatModel."""
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            streaming=streaming,
            callbacks=callbacks or [],
            api_key=os.environ.get("OPENAI_API_KEY"),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        """Return available OpenAI models."""
        return self.MODELS.copy()

    def is_available(self) -> bool:
        """Check if OPENAI_API_KEY is set."""
        return bool(os.environ.get("OPENAI_API_KEY"))
