"""Clear command - clear conversation history."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.agent.core import AgentRunner
    from tui_agent.commands.registry import CommandRegistry


async def clear_command(*args, **context) -> str:
    """Clear all conversation history and start fresh."""
    agent: AgentRunner | None = context.get("agent")
    if agent is None:
        return "Error: Agent not available."

    agent.clear_history()
    return "Conversation cleared. Starting fresh."


def register(registry: CommandRegistry) -> None:
    """Register the clear command."""
    registry.register(
        name="clear",
        description="Clear conversation history and start fresh.",
        handler=clear_command,
    )
