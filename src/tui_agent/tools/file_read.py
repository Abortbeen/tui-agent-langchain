"""File reading tool - supports text, images, and PDFs."""

from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class FileReadInput(BaseModel):
    """Input schema for the FileRead tool."""

    file_path: str = Field(description="Absolute or relative path to the file to read.")
    offset: int = Field(
        default=0,
        description="Line number to start reading from (0-based). Only for text files.",
    )
    limit: int = Field(
        default=2000,
        description="Maximum number of lines to read. Only for text files.",
    )


class FileReadTool(BaseTool):
    """Read file contents with line numbers.

    Supports text files with offset/limit pagination, and reports
    binary file types. For very large files, use offset and limit
    to read specific sections.
    """

    name: str = "file_read"
    description: str = (
        "Read the contents of a file. Returns text with line numbers. "
        "Use offset and limit to read specific sections of large files. "
        "Supports text files of any kind. Returns an error for binary files."
    )
    args_schema: Type[BaseModel] = FileReadInput
    default_cwd: str = "."

    def _resolve_path(self, file_path: str) -> Path:
        """Resolve a file path relative to the working directory."""
        p = Path(file_path)
        if not p.is_absolute():
            p = Path(self.default_cwd) / p
        return p.resolve()

    def _run(
        self,
        file_path: str,
        offset: int = 0,
        limit: int = 2000,
    ) -> str:
        """Read a file and return its contents with line numbers.

        Args:
            file_path: Path to the file.
            offset: Starting line number.
            limit: Maximum lines to return.

        Returns:
            File contents with line numbers, or an error message.
        """
        path = self._resolve_path(file_path)

        if not path.exists():
            return f"Error: File not found: {path}"
        if not path.is_file():
            return f"Error: Not a file: {path}"

        # Check if binary
        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type and mime_type.startswith("image/"):
            return f"[Binary image file: {mime_type}, size: {path.stat().st_size} bytes]"

        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            return f"Error reading file: {e}"

        lines = text.splitlines()
        total_lines = len(lines)

        if offset >= total_lines:
            return f"Error: offset {offset} exceeds file length ({total_lines} lines)."

        selected = lines[offset : offset + limit]
        numbered_lines: list[str] = []
        for i, line in enumerate(selected, start=offset + 1):
            numbered_lines.append(f"{i}\t{line}")

        result = "\n".join(numbered_lines)

        if offset + limit < total_lines:
            remaining = total_lines - (offset + limit)
            result += f"\n\n... ({remaining} more lines. Use offset={offset + limit} to continue.)"

        return result

    async def _arun(
        self,
        file_path: str,
        offset: int = 0,
        limit: int = 2000,
    ) -> str:
        """Async version delegates to sync implementation."""
        return self._run(file_path, offset, limit)
