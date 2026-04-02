"""Diff command - show git changes."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry
    from tui_agent.config import Config


async def diff_command(*args, **context) -> str:
    """Show git diff for the current working directory.

    Usage: /diff [--staged] [file]
    """
    config: Config | None = context.get("config")
    cwd = str(config.working_directory) if config else "."

    cmd = ["git", "diff"]
    if args and "--staged" in args:
        cmd.append("--staged")
        args = [a for a in args if a != "--staged"]
    if args:
        cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=cwd,
        )
        output = result.stdout.strip()
        if not output:
            return "No changes detected. Try `/diff --staged` for staged changes."
        return f"```diff\n{output}\n```"
    except FileNotFoundError:
        return "Error: git is not installed or not in PATH."
    except subprocess.TimeoutExpired:
        return "Error: git diff timed out."
    except Exception as e:
        return f"Error running git diff: {e}"


def register(registry: CommandRegistry) -> None:
    """Register the diff command."""
    registry.register(
        name="diff",
        description="Show git diff for working directory changes.",
        handler=diff_command,
        usage="[--staged] [file]",
    )
