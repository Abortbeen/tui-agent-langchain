"""File creation/overwrite tool."""

from __future__ import annotations

from pathlib import Path
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class FileWriteInput(BaseModel):
    """Input schema for the FileWrite tool."""

    file_path: str = Field(description="Absolute or relative path to the file to write.")
    content: str = Field(description="The complete content to write to the file.")


class FileWriteTool(BaseTool):
    """Write content to a file, creating it if it doesn't exist.

    This tool overwrites the entire file. For partial edits,
    use the file_edit tool instead.
    """

    name: str = "file_write"
    description: str = (
        "Write content to a file, creating parent directories as needed. "
        "This OVERWRITES the entire file. For partial modifications, use file_edit instead. "
        "Prefer file_edit for existing files to avoid losing content."
    )
    args_schema: Type[BaseModel] = FileWriteInput
    default_cwd: str = "."

    def _resolve_path(self, file_path: str) -> Path:
        """Resolve a file path relative to the working directory."""
        p = Path(file_path)
        if not p.is_absolute():
            p = Path(self.default_cwd) / p
        return p.resolve()

    def _run(self, file_path: str, content: str) -> str:
        """Write content to a file.

        Args:
            file_path: Path to the file.
            content: Content to write.

        Returns:
            Success or error message.
        """
        path = self._resolve_path(file_path)

        try:
            # Create parent directories
            path.parent.mkdir(parents=True, exist_ok=True)

            existed = path.exists()
            old_size = path.stat().st_size if existed else 0

            path.write_text(content, encoding="utf-8")

            new_size = path.stat().st_size
            new_lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)

            if existed:
                return (
                    f"File updated: {path}\n"
                    f"Size: {old_size} -> {new_size} bytes, {new_lines} lines"
                )
            else:
                return (
                    f"File created: {path}\n"
                    f"Size: {new_size} bytes, {new_lines} lines"
                )

        except OSError as e:
            return f"Error writing file: {e}"

    async def _arun(self, file_path: str, content: str) -> str:
        """Async version delegates to sync implementation."""
        return self._run(file_path, content)
