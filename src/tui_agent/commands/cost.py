"""Cost command - show token usage and cost tracking."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.agent.core import AgentRunner
    from tui_agent.commands.registry import CommandRegistry


async def cost_command(*args, **context) -> str:
    """Show cumulative token usage and estimated cost."""
    agent: AgentRunner | None = context.get("agent")
    if agent is None:
        return "Error: Agent not available."

    tracker = agent.cost_tracker
    summary = tracker.get_summary()

    lines = [
        "# Usage & Cost Summary\n",
        f"**Model:** {agent.provider_name}:{agent.model_name}",
        f"**Input tokens:**  {summary['input_tokens']:,}",
        f"**Output tokens:** {summary['output_tokens']:,}",
        f"**Total tokens:**  {summary['total_tokens']:,}",
        f"**Estimated cost:** ${summary['total_cost']:.4f}",
        "",
        f"Input cost:  ${summary['input_cost']:.4f}",
        f"Output cost: ${summary['output_cost']:.4f}",
    ]

    return "\n".join(lines)


def register(registry: CommandRegistry) -> None:
    """Register the cost command."""
    registry.register(
        name="cost",
        description="Show token usage and estimated cost for this session.",
        handler=cost_command,
    )
