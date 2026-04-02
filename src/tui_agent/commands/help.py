"""Help command - shows available commands and usage."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def help_command(**context) -> str:
    """Show all available slash commands and their descriptions."""
    registry: CommandRegistry | None = context.get("registry")
    if registry is None:
        return "Error: Command registry not available."

    lines = ["# Available Commands\n"]
    for cmd in registry.list_commands():
        usage = f" {cmd.usage}" if cmd.usage else ""
        lines.append(f"  **/{cmd.name}**{usage}")
        lines.append(f"    {cmd.description}\n")

    lines.append("\n## Keyboard Shortcuts\n")
    lines.append("  **Enter**       - Submit message")
    lines.append("  **Shift+Enter** - New line")
    lines.append("  **Ctrl+L**      - Clear screen")
    lines.append("  **Ctrl+B**      - Toggle sidebar")
    lines.append("  **Ctrl+Q**      - Quit")

    return "\n".join(lines)


def register(registry: CommandRegistry) -> None:
    """Register the help command."""
    registry.register(
        name="help",
        description="Show this help message with all available commands.",
        handler=help_command,
    )
