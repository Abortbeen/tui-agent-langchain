"""Theme definitions for the TUI."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.design import ColorSystem

# Dark theme (default)
DARK_THEME = {
    "background": "#1a1b26",
    "surface": "#24283b",
    "primary": "#7aa2f7",
    "secondary": "#bb9af7",
    "accent": "#7dcfff",
    "warning": "#e0af68",
    "error": "#f7768e",
    "success": "#9ece6a",
    "text": "#c0caf5",
    "text_muted": "#565f89",
    "border": "#3b4261",
    "user_message": "#7aa2f7",
    "assistant_message": "#c0caf5",
    "tool_call": "#bb9af7",
    "tool_result": "#565f89",
}

# Light theme
LIGHT_THEME = {
    "background": "#f5f5f5",
    "surface": "#ffffff",
    "primary": "#2e7de9",
    "secondary": "#9854f1",
    "accent": "#007197",
    "warning": "#8c6c3e",
    "error": "#f52a65",
    "success": "#587539",
    "text": "#343b58",
    "text_muted": "#9699a3",
    "border": "#d4d6db",
    "user_message": "#2e7de9",
    "assistant_message": "#343b58",
    "tool_call": "#9854f1",
    "tool_result": "#9699a3",
}

THEMES = {"dark": DARK_THEME, "light": LIGHT_THEME}

# CSS for the application
APP_CSS = """\
Screen {
    background: $surface;
}

#chat-container {
    height: 1fr;
    overflow-y: auto;
    padding: 0 1;
}

#input-container {
    dock: bottom;
    height: auto;
    max-height: 10;
    padding: 0 1;
    background: $surface;
    border-top: solid $accent;
}

#user-input {
    height: auto;
    min-height: 1;
    max-height: 8;
    margin: 0;
    border: none;
    background: $surface;
}

#status-bar {
    dock: bottom;
    height: 1;
    background: $primary;
    color: $text;
    padding: 0 1;
}

#sidebar {
    dock: left;
    width: 30;
    display: none;
    background: $surface;
    border-right: solid $accent;
    overflow-y: auto;
    padding: 1;
}

.message {
    margin: 0 0 1 0;
    padding: 0 1;
}

.message-user {
    color: $accent;
}

.message-assistant {
    color: $text;
}

.message-tool {
    color: $warning;
    margin-left: 2;
}

.message-error {
    color: $error;
}

.tool-header {
    color: $secondary;
    text-style: bold;
}

.tool-output {
    color: $text-muted;
    margin-left: 2;
    max-height: 20;
    overflow-y: auto;
}

.diff-add {
    color: $success;
}

.diff-remove {
    color: $error;
}
"""
