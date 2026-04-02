"""Git utility functions."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


def is_git_repo(directory: str | Path) -> bool:
    """Check if a directory is inside a git repository.

    Args:
        directory: Path to check.

    Returns:
        True if the directory is in a git repo.
    """
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            capture_output=True, text=True, timeout=5,
            cwd=str(directory),
        )
        return result.returncode == 0 and result.stdout.strip() == "true"
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return False


def get_repo_root(directory: str | Path) -> str | None:
    """Get the root directory of the git repository.

    Args:
        directory: A path inside the repository.

    Returns:
        The repository root path, or None if not a git repo.
    """
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5,
            cwd=str(directory),
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass
    return None


def get_current_branch(directory: str | Path) -> str | None:
    """Get the current git branch name.

    Args:
        directory: A path inside the repository.

    Returns:
        Branch name, or None if not a git repo or detached HEAD.
    """
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True, text=True, timeout=5,
            cwd=str(directory),
        )
        if result.returncode == 0:
            return result.stdout.strip() or None
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass
    return None


def get_status(directory: str | Path) -> str:
    """Get git status --short output.

    Args:
        directory: A path inside the repository.

    Returns:
        Short status string, or error message.
    """
    try:
        result = subprocess.run(
            ["git", "status", "--short"],
            capture_output=True, text=True, timeout=10,
            cwd=str(directory),
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return ""


def get_diff(directory: str | Path, staged: bool = False) -> str:
    """Get git diff output.

    Args:
        directory: A path inside the repository.
        staged: If True, show staged changes only.

    Returns:
        Diff output string.
    """
    cmd = ["git", "diff"]
    if staged:
        cmd.append("--staged")

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30,
            cwd=str(directory),
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return ""


def get_recent_commits(directory: str | Path, count: int = 10) -> list[dict[str, str]]:
    """Get recent commit history.

    Args:
        directory: A path inside the repository.
        count: Number of commits to return.

    Returns:
        List of dicts with 'hash', 'subject', 'author', 'date' keys.
    """
    fmt = "%H%n%s%n%an%n%ai"
    try:
        result = subprocess.run(
            ["git", "log", f"-{count}", f"--format={fmt}"],
            capture_output=True, text=True, timeout=10,
            cwd=str(directory),
        )
        if result.returncode != 0:
            return []

        lines = result.stdout.strip().split("\n")
        commits: list[dict[str, str]] = []
        for i in range(0, len(lines) - 3, 4):
            commits.append({
                "hash": lines[i][:8],
                "subject": lines[i + 1],
                "author": lines[i + 2],
                "date": lines[i + 3],
            })
        return commits

    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return []


def get_changed_files(directory: str | Path) -> dict[str, list[str]]:
    """Get lists of changed files by status.

    Args:
        directory: A path inside the repository.

    Returns:
        Dict with keys 'modified', 'added', 'deleted', 'untracked'.
    """
    result: dict[str, list[str]] = {
        "modified": [],
        "added": [],
        "deleted": [],
        "untracked": [],
    }

    status = get_status(directory)
    if not status:
        return result

    for line in status.splitlines():
        if len(line) < 4:
            continue
        code = line[:2]
        filepath = line[3:].strip()

        if code == "??":
            result["untracked"].append(filepath)
        elif "M" in code:
            result["modified"].append(filepath)
        elif "A" in code:
            result["added"].append(filepath)
        elif "D" in code:
            result["deleted"].append(filepath)

    return result
