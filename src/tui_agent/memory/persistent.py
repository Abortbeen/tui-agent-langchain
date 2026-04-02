"""Persistent memory storage (AGENT.md equivalent to CLAUDE.md)."""

from __future__ import annotations

from pathlib import Path

from tui_agent.config import MEMORY_FILE, CONFIG_DIR


class PersistentMemory:
    """Persistent memory that survives between sessions.

    Stores notes, project context, and user preferences in a
    markdown file (~/.tui-agent/AGENT.md), similar to CLAUDE.md.
    """

    def __init__(self, memory_file: Path | None = None) -> None:
        """Initialize persistent memory.

        Args:
            memory_file: Path to the memory file. Defaults to ~/.tui-agent/AGENT.md.
        """
        self.memory_file = memory_file or MEMORY_FILE

    def load(self) -> str:
        """Load persistent memory from disk.

        Returns:
            The memory file contents, or empty string if not found.
        """
        if self.memory_file.exists():
            try:
                return self.memory_file.read_text(encoding="utf-8")
            except OSError:
                return ""
        return ""

    def save(self, content: str) -> None:
        """Save content to the persistent memory file.

        Args:
            content: Full content to write.
        """
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self.memory_file.write_text(content, encoding="utf-8")

    def append(self, note: str) -> None:
        """Append a note to persistent memory.

        Args:
            note: The note text to append.
        """
        current = self.load()
        if current and not current.endswith("\n"):
            current += "\n"
        current += f"\n{note}\n"
        self.save(current)

    def add_section(self, title: str, content: str) -> None:
        """Add a titled section to persistent memory.

        Args:
            title: Section heading.
            content: Section body text.
        """
        section = f"## {title}\n\n{content}\n"
        self.append(section)

    def clear(self) -> None:
        """Clear all persistent memory."""
        if self.memory_file.exists():
            self.memory_file.unlink()

    def load_project_memory(self, project_dir: Path) -> str:
        """Load project-local memory file (AGENT.md in the project root).

        Args:
            project_dir: The project directory to search in.

        Returns:
            Contents of the project memory file, or empty string.
        """
        for name in ("AGENT.md", ".agent.md", "CLAUDE.md", ".claude.md"):
            candidate = project_dir / name
            if candidate.exists():
                try:
                    return candidate.read_text(encoding="utf-8")
                except OSError:
                    continue
        return ""

    @property
    def exists(self) -> bool:
        """Check if the memory file exists."""
        return self.memory_file.exists()
