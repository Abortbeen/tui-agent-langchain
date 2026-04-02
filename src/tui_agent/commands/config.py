"""Config command - view and modify settings."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry
    from tui_agent.config import Config


async def config_command(*args, **context) -> str:
    """View or modify configuration settings.

    Usage:
        /config                    - Show current config
        /config set key value      - Set a config value
        /config save               - Save config to disk
    """
    config: Config | None = context.get("config")
    if config is None:
        return "Error: Config not available."

    if not args:
        lines = [
            "# Current Configuration\n",
            f"**Provider:** {config.provider}",
            f"**Model:** {config.model}",
            f"**Working directory:** {config.working_directory}",
            f"**Temperature:** {config.temperature}",
            f"**Max tokens:** {config.max_tokens}",
            f"**Auto-approve:** {config.auto_approve}",
            f"**Max conversation tokens:** {config.max_conversation_tokens:,}",
            "",
            "Use `/config set <key> <value>` to change settings.",
            "Use `/config save` to persist to disk.",
        ]
        return "\n".join(lines)

    action = args[0]

    if action == "save":
        config.save()
        return "Configuration saved to disk."

    if action == "set" and len(args) >= 3:
        key, value = args[1], " ".join(args[2:])
        settable = {
            "temperature": lambda v: setattr(config, "temperature", float(v)),
            "max_tokens": lambda v: setattr(config, "max_tokens", int(v)),
            "auto_approve": lambda v: setattr(config, "auto_approve", v.lower() in ("true", "1", "yes")),
            "max_conversation_tokens": lambda v: setattr(config, "max_conversation_tokens", int(v)),
        }

        setter = settable.get(key)
        if setter is None:
            available = ", ".join(settable.keys())
            return f"Unknown setting: {key}\nConfigurable settings: {available}"

        try:
            setter(value)
            return f"Set **{key}** = {value}"
        except (ValueError, TypeError) as e:
            return f"Invalid value for {key}: {e}"

    return "Usage: /config [set <key> <value> | save]"


def register(registry: CommandRegistry) -> None:
    """Register the config command."""
    registry.register(
        name="config",
        description="View or modify configuration settings.",
        handler=config_command,
        usage="[set <key> <value> | save]",
    )
