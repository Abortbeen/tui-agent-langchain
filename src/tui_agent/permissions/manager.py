"""Tool permission management."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PermissionLevel(Enum):
    """Permission levels for tool execution."""

    ALWAYS_ALLOW = "always_allow"
    ASK = "ask"
    ALWAYS_DENY = "always_deny"


@dataclass
class PermissionRule:
    """A permission rule for a specific tool or command."""

    tool_name: str
    level: PermissionLevel = PermissionLevel.ASK
    allowed_patterns: list[str] = field(default_factory=list)
    denied_patterns: list[str] = field(default_factory=list)


class PermissionManager:
    """Manages permissions for tool execution.

    Controls which tools can run automatically and which require
    user confirmation. Supports per-tool and per-pattern rules.
    """

    # Tools that are always safe to run without confirmation
    SAFE_TOOLS = frozenset({
        "file_read",
        "glob",
        "grep",
    })

    # Tools that should always prompt for confirmation
    DANGEROUS_TOOLS = frozenset({
        "bash",
        "file_write",
        "file_edit",
    })

    def __init__(self, auto_approve: bool = False) -> None:
        """Initialize the permission manager.

        Args:
            auto_approve: If True, skip all permission prompts.
        """
        self.auto_approve = auto_approve
        self._rules: dict[str, PermissionRule] = {}
        self._session_approvals: set[str] = set()

    def check_permission(
        self,
        tool_name: str,
        tool_input: dict[str, Any] | None = None,
    ) -> bool:
        """Check if a tool call is permitted.

        Args:
            tool_name: Name of the tool to check.
            tool_input: The tool's input arguments.

        Returns:
            True if the tool call is permitted without user confirmation.
        """
        if self.auto_approve:
            return True

        # Check custom rules first
        rule = self._rules.get(tool_name)
        if rule:
            if rule.level == PermissionLevel.ALWAYS_ALLOW:
                return True
            if rule.level == PermissionLevel.ALWAYS_DENY:
                return False
            # Check patterns for bash commands
            if tool_input and rule.allowed_patterns:
                cmd = tool_input.get("command", "")
                for pattern in rule.allowed_patterns:
                    if cmd.startswith(pattern):
                        return True

        # Check session approvals
        approval_key = self._make_approval_key(tool_name, tool_input)
        if approval_key in self._session_approvals:
            return True

        # Default: safe tools auto-approve, dangerous tools require confirmation
        return tool_name in self.SAFE_TOOLS

    def approve_once(
        self,
        tool_name: str,
        tool_input: dict[str, Any] | None = None,
    ) -> None:
        """Grant one-time approval for a tool call.

        Args:
            tool_name: Tool name.
            tool_input: Tool input arguments.
        """
        key = self._make_approval_key(tool_name, tool_input)
        self._session_approvals.add(key)

    def approve_session(self, tool_name: str) -> None:
        """Approve a tool for the entire session.

        Args:
            tool_name: Tool name to always allow.
        """
        self._rules[tool_name] = PermissionRule(
            tool_name=tool_name,
            level=PermissionLevel.ALWAYS_ALLOW,
        )

    def add_rule(self, rule: PermissionRule) -> None:
        """Add a custom permission rule.

        Args:
            rule: The permission rule to add.
        """
        self._rules[rule.tool_name] = rule

    def needs_confirmation(
        self,
        tool_name: str,
        tool_input: dict[str, Any] | None = None,
    ) -> bool:
        """Check if a tool call needs user confirmation.

        Args:
            tool_name: Tool name.
            tool_input: Tool input arguments.

        Returns:
            True if user confirmation is needed.
        """
        return not self.check_permission(tool_name, tool_input)

    def _make_approval_key(
        self,
        tool_name: str,
        tool_input: dict[str, Any] | None,
    ) -> str:
        """Create a hashable key for an approval.

        Args:
            tool_name: Tool name.
            tool_input: Tool input arguments.

        Returns:
            String key for the approval.
        """
        if tool_input:
            # For bash, key on the command
            cmd = tool_input.get("command", "")
            if cmd:
                return f"{tool_name}:{cmd}"
        return tool_name
