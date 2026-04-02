"""Compact command - compress conversation context."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.agent.core import AgentRunner
    from tui_agent.commands.registry import CommandRegistry


async def compact_command(*args, **context) -> str:
    """Compress conversation history to save context window space.

    Usage: /compact [keep_last_n]
    """
    agent: AgentRunner | None = context.get("agent")
    if agent is None:
        return "Error: Agent not available."

    keep = 10
    if args:
        try:
            keep = int(args[0])
        except ValueError:
            return "Usage: /compact [number_of_messages_to_keep]"

    agent.compact_history(keep_last_n=keep)
    return (
        f"Compacted conversation history.\n"
        f"Started a new conversation thread (keeping no prior messages in context)."
    )


def register(registry: CommandRegistry) -> None:
    """Register the compact command."""
    registry.register(
        name="compact",
        description="Compress conversation history, keeping recent messages.",
        handler=compact_command,
        usage="[keep_last_n=10]",
    )
