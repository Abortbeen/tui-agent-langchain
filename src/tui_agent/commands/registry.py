"""Slash command registry."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Awaitable


@dataclass
class SlashCommand:
    """Definition of a slash command."""

    name: str
    description: str
    handler: Callable[..., Awaitable[str]]
    usage: str = ""


class CommandRegistry:
    """Registry for slash commands.

    Commands are registered by name and can be looked up and executed
    from user input.
    """

    def __init__(self) -> None:
        self._commands: dict[str, SlashCommand] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable[..., Awaitable[str]],
        usage: str = "",
    ) -> None:
        """Register a slash command.

        Args:
            name: Command name (without the leading /).
            description: Short description of what the command does.
            handler: Async function that executes the command.
            usage: Usage string showing arguments.
        """
        self._commands[name] = SlashCommand(
            name=name,
            description=description,
            handler=handler,
            usage=usage,
        )

    def get(self, name: str) -> SlashCommand | None:
        """Look up a command by name.

        Args:
            name: Command name (without the leading /).

        Returns:
            The SlashCommand or None if not found.
        """
        return self._commands.get(name)

    def list_commands(self) -> list[SlashCommand]:
        """Return all registered commands sorted by name."""
        return sorted(self._commands.values(), key=lambda c: c.name)

    def parse_input(self, text: str) -> tuple[str | None, list[str]]:
        """Parse user input into a command name and arguments.

        Args:
            text: Raw user input (e.g., "/model openai gpt-4o").

        Returns:
            Tuple of (command_name, args) or (None, []) if not a command.
        """
        text = text.strip()
        if not text.startswith("/"):
            return None, []

        parts = text[1:].split()
        if not parts:
            return None, []

        return parts[0], parts[1:]

    async def execute(self, text: str, **context: Any) -> str | None:
        """Parse and execute a slash command.

        Args:
            text: Raw user input.
            **context: Additional context passed to the handler.

        Returns:
            Command output string, or None if not a command.
        """
        cmd_name, args = self.parse_input(text)
        if cmd_name is None:
            return None

        cmd = self.get(cmd_name)
        if cmd is None:
            available = ", ".join(f"/{c.name}" for c in self.list_commands())
            return f"Unknown command: /{cmd_name}\nAvailable commands: {available}"

        try:
            return await cmd.handler(*args, **context)
        except TypeError as e:
            return f"Command error: {e}\nUsage: /{cmd.name} {cmd.usage}"
        except Exception as e:
            return f"Command error: {e}"
