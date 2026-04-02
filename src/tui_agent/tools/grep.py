"""Content search tool using ripgrep or fallback regex search."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class GrepInput(BaseModel):
    """Input schema for the Grep tool."""

    pattern: str = Field(description="Regular expression pattern to search for.")
    path: str | None = Field(
        default=None,
        description="File or directory to search in. Defaults to working directory.",
    )
    glob: str | None = Field(
        default=None,
        description='Glob pattern to filter files (e.g., "*.py", "*.{ts,tsx}").',
    )
    case_insensitive: bool = Field(
        default=False,
        description="Enable case-insensitive search.",
    )
    output_mode: str = Field(
        default="files_with_matches",
        description='Output mode: "content" (matching lines), "files_with_matches" (file paths only), "count" (match counts).',
    )
    context_lines: int = Field(
        default=0,
        description="Number of context lines to show before and after each match (only for content mode).",
    )
    max_results: int = Field(
        default=250,
        description="Maximum number of results to return.",
    )


class GrepTool(BaseTool):
    """Search file contents using regex patterns.

    Uses ripgrep (rg) when available for performance, with a pure-Python
    fallback for environments without ripgrep.
    """

    name: str = "grep"
    description: str = (
        "Search file contents using regex patterns. Supports filtering by file type "
        "with glob patterns. Modes: 'files_with_matches' (default) returns just file paths, "
        "'content' returns matching lines with context, 'count' returns match counts."
    )
    args_schema: Type[BaseModel] = GrepInput
    default_cwd: str = "."

    def _has_ripgrep(self) -> bool:
        """Check if ripgrep is available."""
        try:
            subprocess.run(["rg", "--version"], capture_output=True, timeout=5)
            return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def _run_ripgrep(
        self,
        pattern: str,
        path: str,
        glob_filter: str | None,
        case_insensitive: bool,
        output_mode: str,
        context_lines: int,
        max_results: int,
    ) -> str:
        """Run search using ripgrep."""
        cmd = ["rg", "--no-heading"]

        if output_mode == "files_with_matches":
            cmd.append("-l")
        elif output_mode == "count":
            cmd.append("-c")
        else:
            cmd.append("-n")  # line numbers
            if context_lines > 0:
                cmd.extend(["-C", str(context_lines)])

        if case_insensitive:
            cmd.append("-i")

        if glob_filter:
            cmd.extend(["--glob", glob_filter])

        cmd.extend(["--max-count", "1000"])
        cmd.append(pattern)
        cmd.append(path)

        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30
            )
            output = result.stdout.strip()
            if not output:
                return f"No matches found for pattern '{pattern}'"

            lines = output.splitlines()
            if len(lines) > max_results:
                lines = lines[:max_results]
                output = "\n".join(lines)
                output += f"\n\n... (truncated to {max_results} results)"
            return output

        except subprocess.TimeoutExpired:
            return "Error: Search timed out after 30 seconds."
        except OSError as e:
            return f"Error running ripgrep: {e}"

    def _run_python_fallback(
        self,
        pattern: str,
        path: str,
        glob_filter: str | None,
        case_insensitive: bool,
        output_mode: str,
        context_lines: int,
        max_results: int,
    ) -> str:
        """Run search using pure Python as a fallback."""
        base = Path(path).resolve()
        flags = re.IGNORECASE if case_insensitive else 0

        try:
            regex = re.compile(pattern, flags)
        except re.error as e:
            return f"Error: Invalid regex pattern: {e}"

        # Collect files
        if base.is_file():
            files = [base]
        else:
            glob_pat = glob_filter or "**/*"
            files = [f for f in base.glob(glob_pat) if f.is_file()]

        results: list[str] = []
        for fpath in files:
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            lines = content.splitlines()
            file_matches: list[tuple[int, str]] = []

            for i, line in enumerate(lines):
                if regex.search(line):
                    file_matches.append((i + 1, line))

            if not file_matches:
                continue

            rel = fpath.relative_to(base) if base.is_dir() else fpath.name

            if output_mode == "files_with_matches":
                results.append(str(rel))
            elif output_mode == "count":
                results.append(f"{rel}:{len(file_matches)}")
            else:
                for lineno, line_text in file_matches:
                    results.append(f"{rel}:{lineno}:{line_text}")

            if len(results) >= max_results:
                break

        if not results:
            return f"No matches found for pattern '{pattern}'"

        output = "\n".join(results[:max_results])
        if len(results) > max_results:
            output += f"\n\n... (truncated to {max_results} results)"
        return output

    def _run(
        self,
        pattern: str,
        path: str | None = None,
        glob: str | None = None,
        case_insensitive: bool = False,
        output_mode: str = "files_with_matches",
        context_lines: int = 0,
        max_results: int = 250,
    ) -> str:
        """Search for a pattern in files.

        Args:
            pattern: Regex pattern to search.
            path: File or directory to search.
            glob: Glob filter for file types.
            case_insensitive: Case-insensitive flag.
            output_mode: Output format.
            context_lines: Context lines for content mode.
            max_results: Max results to return.

        Returns:
            Search results or error message.
        """
        search_path = path or self.default_cwd

        if self._has_ripgrep():
            return self._run_ripgrep(
                pattern, search_path, glob, case_insensitive,
                output_mode, context_lines, max_results,
            )
        return self._run_python_fallback(
            pattern, search_path, glob, case_insensitive,
            output_mode, context_lines, max_results,
        )

    async def _arun(
        self,
        pattern: str,
        path: str | None = None,
        glob: str | None = None,
        case_insensitive: bool = False,
        output_mode: str = "files_with_matches",
        context_lines: int = 0,
        max_results: int = 250,
    ) -> str:
        """Async version delegates to sync implementation."""
        return self._run(
            pattern, path, glob, case_insensitive,
            output_mode, context_lines, max_results,
        )
