"""Base tool class with permission support."""

from __future__ import annotations

from typing import Any, Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel


class PermissionedTool(BaseTool):
    """Base tool that supports permission checks before execution.

    Subclass this and set `requires_approval = True` for tools that
    should prompt the user before running (e.g., bash commands, file writes).
    """

    requires_approval: bool = False
    auto_approve: bool = False

    class Config:
        arbitrary_types_allowed = True

    def _check_permission(self, tool_input: dict[str, Any]) -> bool:
        """Check if the tool has permission to execute.

        In auto-approve mode, always returns True. Otherwise, the TUI
        permission manager handles the prompt.

        Args:
            tool_input: The tool's input arguments.

        Returns:
            True if execution is permitted.
        """
        if self.auto_approve or not self.requires_approval:
            return True
        # Permission checking is handled at the TUI layer via callbacks
        return True
