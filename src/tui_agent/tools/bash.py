"""Shell command execution tool."""

from __future__ import annotations

import asyncio
import os
import subprocess
from typing import Any, Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class BashInput(BaseModel):
    """Input schema for the Bash tool."""

    command: str = Field(description="The shell command to execute.")
    timeout: int = Field(
        default=120,
        description="Timeout in seconds (max 600).",
    )
    working_directory: str | None = Field(
        default=None,
        description="Working directory for the command. Defaults to the agent's cwd.",
    )


class BashTool(BaseTool):
    """Execute shell commands and return their output.

    Supports running any shell command with configurable timeout
    and working directory. Captures both stdout and stderr.
    """

    name: str = "bash"
    description: str = (
        "Execute a shell command and return its output. Use for running programs, "
        "git commands, package managers, build tools, tests, etc. "
        "Avoid destructive commands unless explicitly requested by the user."
    )
    args_schema: Type[BaseModel] = BashInput
    default_cwd: str = "."

    def _run(
        self,
        command: str,
        timeout: int = 120,
        working_directory: str | None = None,
    ) -> str:
        """Execute a shell command synchronously.

        Args:
            command: Shell command string.
            timeout: Max seconds to wait.
            working_directory: Directory to run in.

        Returns:
            Combined stdout and stderr output.
        """
        cwd = working_directory or self.default_cwd
        timeout = min(timeout, 600)

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=cwd,
                env={**os.environ, "TERM": "dumb", "NO_COLOR": "1"},
            )
            output_parts: list[str] = []
            if result.stdout:
                output_parts.append(result.stdout)
            if result.stderr:
                output_parts.append(f"STDERR:\n{result.stderr}")
            if result.returncode != 0:
                output_parts.append(f"\nExit code: {result.returncode}")

            output = "\n".join(output_parts) if output_parts else "(no output)"

            # Truncate very long output
            if len(output) > 50_000:
                output = output[:25_000] + "\n\n... (output truncated) ...\n\n" + output[-25_000:]

            return output

        except subprocess.TimeoutExpired:
            return f"Error: Command timed out after {timeout} seconds."
        except FileNotFoundError:
            return f"Error: Working directory '{cwd}' not found."
        except OSError as e:
            return f"Error executing command: {e}"

    async def _arun(
        self,
        command: str,
        timeout: int = 120,
        working_directory: str | None = None,
    ) -> str:
        """Execute a shell command asynchronously.

        Args:
            command: Shell command string.
            timeout: Max seconds to wait.
            working_directory: Directory to run in.

        Returns:
            Combined stdout and stderr output.
        """
        cwd = working_directory or self.default_cwd
        timeout = min(timeout, 600)

        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
                env={**os.environ, "TERM": "dumb", "NO_COLOR": "1"},
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )

            output_parts: list[str] = []
            if stdout:
                output_parts.append(stdout.decode("utf-8", errors="replace"))
            if stderr:
                output_parts.append(
                    f"STDERR:\n{stderr.decode('utf-8', errors='replace')}"
                )
            if proc.returncode != 0:
                output_parts.append(f"\nExit code: {proc.returncode}")

            output = "\n".join(output_parts) if output_parts else "(no output)"

            if len(output) > 50_000:
                output = output[:25_000] + "\n\n... (output truncated) ...\n\n" + output[-25_000:]

            return output

        except asyncio.TimeoutError:
            return f"Error: Command timed out after {timeout} seconds."
        except FileNotFoundError:
            return f"Error: Working directory '{cwd}' not found."
        except OSError as e:
            return f"Error executing command: {e}"
