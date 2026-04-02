"""File pattern matching tool using glob."""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class GlobInput(BaseModel):
    """Input schema for the Glob tool."""

    pattern: str = Field(
        description='Glob pattern to match files (e.g., "**/*.py", "src/**/*.ts").'
    )
    path: str | None = Field(
        default=None,
        description="Directory to search in. Defaults to the working directory.",
    )


class GlobTool(BaseTool):
    """Find files matching glob patterns.

    Fast file pattern matching across the codebase. Results are
    sorted by modification time (most recent first).
    """

    name: str = "glob"
    description: str = (
        "Find files matching a glob pattern. Use patterns like '**/*.py' to find "
        "Python files, 'src/**/*.ts' for TypeScript files in src/, etc. "
        "Returns file paths sorted by modification time (newest first)."
    )
    args_schema: Type[BaseModel] = GlobInput
    default_cwd: str = "."

    def _run(self, pattern: str, path: str | None = None) -> str:
        """Find files matching a glob pattern.

        Args:
            pattern: Glob pattern string.
            path: Base directory to search in.

        Returns:
            Newline-separated list of matching file paths.
        """
        base = Path(path) if path else Path(self.default_cwd)
        base = base.resolve()

        if not base.exists():
            return f"Error: Directory not found: {base}"
        if not base.is_dir():
            return f"Error: Not a directory: {base}"

        try:
            matches = list(base.glob(pattern))
        except ValueError as e:
            return f"Error: Invalid glob pattern: {e}"

        # Filter out hidden/ignored directories
        filtered: list[Path] = []
        for m in matches:
            if m.is_file():
                parts = m.relative_to(base).parts
                if not any(p.startswith(".") and p not in (".", "..") for p in parts):
                    filtered.append(m)

        # Sort by modification time, newest first
        filtered.sort(key=lambda p: p.stat().st_mtime, reverse=True)

        # Limit results
        max_results = 250
        truncated = len(filtered) > max_results
        filtered = filtered[:max_results]

        if not filtered:
            return f"No files matching '{pattern}' found in {base}"

        lines = [str(f.relative_to(base)) for f in filtered]
        result = "\n".join(lines)

        if truncated:
            result += f"\n\n... (showing first {max_results} of {len(matches)} matches)"

        return result

    async def _arun(self, pattern: str, path: str | None = None) -> str:
        """Async version delegates to sync implementation."""
        return self._run(pattern, path)
