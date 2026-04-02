"""Google/Gemini LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class GoogleProvider(LLMProvider):
    """Provider for Google Gemini models."""

    name = "google"

    MODELS = [
        "gemini-2.0-flash",
        "gemini-1.5-pro",
        "gemini-1.5-flash",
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
        """Create a Google Gemini ChatModel."""
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            max_output_tokens=max_tokens,
            streaming=streaming,
            callbacks=callbacks or [],
            google_api_key=os.environ.get("GOOGLE_API_KEY"),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        """Return available Google models."""
        return self.MODELS.copy()

    def is_available(self) -> bool:
        """Check if GOOGLE_API_KEY is set."""
        return bool(os.environ.get("GOOGLE_API_KEY"))
