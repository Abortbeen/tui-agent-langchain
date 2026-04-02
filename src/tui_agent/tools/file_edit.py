"""Partial file modification tool using string replacement."""

from __future__ import annotations

from pathlib import Path
from typing import Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class FileEditInput(BaseModel):
    """Input schema for the FileEdit tool."""

    file_path: str = Field(description="Absolute or relative path to the file to edit.")
    old_string: str = Field(description="The exact text to find and replace. Must be unique in the file.")
    new_string: str = Field(description="The replacement text. Must differ from old_string.")
    replace_all: bool = Field(
        default=False,
        description="If True, replace all occurrences. If False (default), the old_string must be unique.",
    )


class FileEditTool(BaseTool):
    """Edit a file by replacing specific strings.

    Performs exact string matching and replacement. The old_string must
    be found in the file exactly as specified (including whitespace and
    indentation). By default, old_string must be unique in the file.
    """

    name: str = "file_edit"
    description: str = (
        "Edit a file by replacing an exact string with a new string. "
        "The old_string must match exactly (including whitespace/indentation). "
        "By default old_string must appear exactly once in the file. "
        "Set replace_all=True to replace all occurrences. "
        "Always read the file first to get the exact text to replace."
    )
    args_schema: Type[BaseModel] = FileEditInput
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
        old_string: str,
        new_string: str,
        replace_all: bool = False,
    ) -> str:
        """Edit a file by string replacement.

        Args:
            file_path: Path to the file.
            old_string: Text to find.
            new_string: Replacement text.
            replace_all: Replace all occurrences if True.

        Returns:
            Success message with details, or error message.
        """
        path = self._resolve_path(file_path)

        if not path.exists():
            return f"Error: File not found: {path}"
        if not path.is_file():
            return f"Error: Not a file: {path}"

        if old_string == new_string:
            return "Error: old_string and new_string are identical. No changes needed."

        try:
            content = path.read_text(encoding="utf-8")
        except OSError as e:
            return f"Error reading file: {e}"

        count = content.count(old_string)

        if count == 0:
            # Try to give a helpful suggestion
            stripped = old_string.strip()
            if stripped and stripped in content:
                return (
                    f"Error: old_string not found exactly as specified in {path}. "
                    f"However, a stripped version was found. Check whitespace/indentation."
                )
            return f"Error: old_string not found in {path}. Read the file first to get the exact text."

        if count > 1 and not replace_all:
            return (
                f"Error: old_string appears {count} times in {path}. "
                f"Provide more context to make it unique, or set replace_all=True."
            )

        if replace_all:
            new_content = content.replace(old_string, new_string)
        else:
            new_content = content.replace(old_string, new_string, 1)

        try:
            path.write_text(new_content, encoding="utf-8")
        except OSError as e:
            return f"Error writing file: {e}"

        replacements = count if replace_all else 1
        return (
            f"Successfully edited {path}\n"
            f"Replacements made: {replacements}\n"
            f"Lines changed: {old_string.count(chr(10))} -> {new_string.count(chr(10))}"
        )

    async def _arun(
        self,
        file_path: str,
        old_string: str,
        new_string: str,
        replace_all: bool = False,
    ) -> str:
        """Async version delegates to sync implementation."""
        return self._run(file_path, old_string, new_string, replace_all)
