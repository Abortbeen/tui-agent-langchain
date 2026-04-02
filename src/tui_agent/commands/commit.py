"""Commit command - create a git commit."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry
    from tui_agent.config import Config


async def commit_command(*args, **context) -> str:
    """Create a git commit with the current staged changes.

    Usage:
        /commit                    - Show status and prompt for message
        /commit <message>          - Commit with the given message
    """
    config: Config | None = context.get("config")
    cwd = str(config.working_directory) if config else "."

    if not args:
        # Show git status
        try:
            status = subprocess.run(
                ["git", "status", "--short"],
                capture_output=True, text=True, timeout=10, cwd=cwd,
            )
            diff_stat = subprocess.run(
                ["git", "diff", "--stat", "--staged"],
                capture_output=True, text=True, timeout=10, cwd=cwd,
            )

            lines = ["# Git Status\n"]
            if status.stdout.strip():
                lines.append(f"```\n{status.stdout.strip()}\n```\n")
            else:
                lines.append("No changes detected.\n")

            if diff_stat.stdout.strip():
                lines.append(f"**Staged changes:**\n```\n{diff_stat.stdout.strip()}\n```\n")
            else:
                lines.append("No staged changes. Use `git add` to stage files first.\n")

            lines.append("Usage: `/commit <your commit message>`")
            return "\n".join(lines)

        except Exception as e:
            return f"Error checking git status: {e}"

    message = " ".join(args)

    try:
        # Check for staged changes
        staged = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            capture_output=True, timeout=10, cwd=cwd,
        )

        if staged.returncode == 0:
            return (
                "No staged changes to commit. Stage files first:\n"
                "  `git add <files>` or `git add -A`"
            )

        # Create the commit
        result = subprocess.run(
            ["git", "commit", "-m", message],
            capture_output=True, text=True, timeout=30, cwd=cwd,
        )

        if result.returncode == 0:
            return f"Committed successfully:\n```\n{result.stdout.strip()}\n```"
        else:
            error = result.stderr.strip() or result.stdout.strip()
            return f"Commit failed:\n```\n{error}\n```"

    except FileNotFoundError:
        return "Error: git is not installed or not in PATH."
    except subprocess.TimeoutExpired:
        return "Error: git commit timed out."
    except Exception as e:
        return f"Error: {e}"


def register(registry: CommandRegistry) -> None:
    """Register the commit command."""
    registry.register(
        name="commit",
        description="Create a git commit with staged changes.",
        handler=commit_command,
        usage="[message]",
    )
