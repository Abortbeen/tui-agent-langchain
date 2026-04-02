"""Ollama (local) LLM provider."""

from __future__ import annotations

from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class OllamaProvider(LLMProvider):
    """Provider for local Ollama models."""

    name = "ollama"

    MODELS = [
        "llama3.1",
        "llama3.1:70b",
        "codellama",
        "deepseek-coder-v2",
        "mixtral",
        "qwen2.5-coder",
    ]

    def __init__(self, base_url: str = "http://localhost:11434") -> None:
        self.base_url = base_url

    def create_chat_model(
        self,
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 8192,
        streaming: bool = True,
        callbacks: list[BaseCallbackHandler] | None = None,
        **kwargs: Any,
    ) -> BaseChatModel:
        """Create an Ollama ChatModel."""
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model,
            temperature=temperature,
            num_predict=max_tokens,
            callbacks=callbacks or [],
            base_url=self.base_url,
            **kwargs,
        )

    def list_models(self) -> list[str]:
        """Return commonly available Ollama models."""
        return self.MODELS.copy()

    def is_available(self) -> bool:
        """Check if Ollama is reachable."""
        import httpx

        try:
            resp = httpx.get(f"{self.base_url}/api/tags", timeout=2.0)
            return resp.status_code == 200
        except (httpx.ConnectError, httpx.TimeoutException, OSError):
            return False
