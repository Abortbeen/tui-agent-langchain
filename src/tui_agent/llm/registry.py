"""Provider registry - maps provider names to implementations."""

from __future__ import annotations

from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel

from tui_agent.llm.anthropic import AnthropicProvider
from tui_agent.llm.google import GoogleProvider
from tui_agent.llm.ollama import OllamaProvider
from tui_agent.llm.openai import OpenAIProvider
from tui_agent.llm.provider import LLMProvider

_PROVIDERS: dict[str, LLMProvider] = {
    "anthropic": AnthropicProvider(),
    "openai": OpenAIProvider(),
    "google": GoogleProvider(),
    "ollama": OllamaProvider(),
}


def get_provider(name: str) -> LLMProvider:
    """Get a provider instance by name.

    Args:
        name: Provider name (anthropic, openai, google, ollama).

    Returns:
        The LLMProvider instance.

    Raises:
        ValueError: If the provider name is unknown.
    """
    provider = _PROVIDERS.get(name)
    if provider is None:
        available = ", ".join(_PROVIDERS.keys())
        raise ValueError(f"Unknown provider '{name}'. Available: {available}")
    return provider


def create_llm(
    provider: str,
    model: str,
    temperature: float = 0.0,
    max_tokens: int = 8192,
    streaming: bool = True,
    callbacks: list[BaseCallbackHandler] | None = None,
    **kwargs: Any,
) -> BaseChatModel:
    """Create an LLM instance from provider name and model.

    Args:
        provider: Provider name.
        model: Model identifier.
        temperature: Sampling temperature.
        max_tokens: Maximum tokens to generate.
        streaming: Enable streaming.
        callbacks: Streaming callback handlers.
        **kwargs: Extra provider-specific options.

    Returns:
        A configured BaseChatModel.
    """
    p = get_provider(provider)
    return p.create_chat_model(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        streaming=streaming,
        callbacks=callbacks,
        **kwargs,
    )


def list_providers() -> list[str]:
    """Return all registered provider names."""
    return list(_PROVIDERS.keys())


def list_available_providers() -> list[str]:
    """Return provider names that are currently available."""
    return [name for name, p in _PROVIDERS.items() if p.is_available()]


def list_models(provider: str) -> list[str]:
    """Return models for a given provider."""
    return get_provider(provider).list_models()
