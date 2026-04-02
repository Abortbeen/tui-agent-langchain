"""Token counting utilities."""

from __future__ import annotations

from functools import lru_cache


@lru_cache(maxsize=8)
def _get_encoding(model: str):
    """Get the tiktoken encoding for a model, with caching.

    Args:
        model: Model name to get encoding for.

    Returns:
        A tiktoken Encoding instance.
    """
    try:
        import tiktoken

        try:
            return tiktoken.encoding_for_model(model)
        except KeyError:
            # Fall back to cl100k_base for unknown models
            return tiktoken.get_encoding("cl100k_base")
    except ImportError:
        return None


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """Count the number of tokens in a text string.

    Uses tiktoken when available, falls back to a rough character-based estimate.

    Args:
        text: The text to count tokens for.
        model: Model name for tokenizer selection.

    Returns:
        Estimated token count.
    """
    encoding = _get_encoding(model)
    if encoding is not None:
        return len(encoding.encode(text))
    # Rough fallback: ~4 characters per token for English
    return len(text) // 4


def count_message_tokens(
    messages: list[dict[str, str]],
    model: str = "gpt-4o",
) -> int:
    """Count tokens in a list of chat messages.

    Accounts for message formatting overhead (role tokens, separators).

    Args:
        messages: List of message dicts with 'role' and 'content'.
        model: Model name for tokenizer selection.

    Returns:
        Total estimated token count.
    """
    total = 0
    for msg in messages:
        # ~4 tokens per message for formatting overhead
        total += 4
        total += count_tokens(msg.get("content", ""), model)
        total += count_tokens(msg.get("role", ""), model)
    total += 2  # Priming tokens
    return total


def truncate_to_token_limit(
    text: str,
    max_tokens: int,
    model: str = "gpt-4o",
) -> str:
    """Truncate text to fit within a token limit.

    Args:
        text: Text to truncate.
        max_tokens: Maximum tokens allowed.
        model: Model name for tokenizer selection.

    Returns:
        Truncated text that fits within the token limit.
    """
    encoding = _get_encoding(model)
    if encoding is not None:
        tokens = encoding.encode(text)
        if len(tokens) <= max_tokens:
            return text
        truncated_tokens = tokens[:max_tokens]
        return encoding.decode(truncated_tokens) + "\n... (truncated)"

    # Fallback: character-based estimate
    char_limit = max_tokens * 4
    if len(text) <= char_limit:
        return text
    return text[:char_limit] + "\n... (truncated)"
