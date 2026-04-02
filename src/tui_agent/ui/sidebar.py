"""File tree / context sidebar widget."""

from __future__ import annotations

from pathlib import Path

from textual.widgets import Static, Tree
from textual.containers import Vertical


class FileTreeSidebar(Vertical):
    """Sidebar showing the project file tree.

    Displays a navigable tree of files in the working directory,
    respecting common ignore patterns.
    """

    DEFAULT_CSS = """
    FileTreeSidebar {
        dock: left;
        width: 30;
        display: none;
        background: $surface;
        border-right: solid $accent;
        overflow-y: auto;
        padding: 1;
    }
    """

    IGNORE_DIRS = {
        ".git", "__pycache__", "node_modules", ".venv", "venv",
        ".mypy_cache", ".ruff_cache", ".pytest_cache", "dist",
        "build", ".eggs", ".tox", ".nox", "htmlcov",
    }
    IGNORE_EXTENSIONS = {".pyc", ".pyo", ".so", ".dylib"}

    def __init__(
        self,
        working_directory: Path,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self._cwd = working_directory
        self._tree: Tree[str] | None = None

    def compose(self):
        """Compose the sidebar with a file tree."""
        tree: Tree[str] = Tree(str(self._cwd.name or self._cwd))
        tree.root.expand()
        self._tree = tree
        yield tree

    def on_mount(self) -> None:
        """Populate the file tree when mounted."""
        if self._tree is not None:
            self._populate_tree(self._tree.root, self._cwd, depth=0)

    def _populate_tree(self, node, path: Path, depth: int) -> None:
        """Recursively populate the tree from a directory.

        Args:
            node: The tree node to populate.
            path: Directory path to scan.
            depth: Current recursion depth (limited to 4).
        """
        if depth > 4:
            return

        try:
            entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        except PermissionError:
            return

        for entry in entries:
            if entry.name.startswith(".") and entry.name not in (".", ".."):
                continue
            if entry.is_dir():
                if entry.name in self.IGNORE_DIRS:
                    continue
                child = node.add(f"📁 {entry.name}", data=str(entry))
                self._populate_tree(child, entry, depth + 1)
            else:
                if entry.suffix in self.IGNORE_EXTENSIONS:
                    continue
                node.add_leaf(f"📄 {entry.name}", data=str(entry))

    def refresh_tree(self) -> None:
        """Refresh the file tree."""
        if self._tree is not None:
            self._tree.clear()
            self._tree.root.expand()
            self._populate_tree(self._tree.root, self._cwd, depth=0)

    def toggle(self) -> None:
        """Toggle sidebar visibility."""
        self.display = not self.display
