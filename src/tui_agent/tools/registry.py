"""Tool registry - creates and configures all available tools."""

from __future__ import annotations

from langchain_core.tools import BaseTool

from tui_agent.config import Config
from tui_agent.tools.bash import BashTool
from tui_agent.tools.file_edit import FileEditTool
from tui_agent.tools.file_read import FileReadTool
from tui_agent.tools.file_write import FileWriteTool
from tui_agent.tools.glob_tool import GlobTool
from tui_agent.tools.grep import GrepTool
from tui_agent.tools.web_fetch import WebFetchTool
from tui_agent.tools.web_search import WebSearchTool


def create_all_tools(config: Config) -> list[BaseTool]:
    """Create and configure all tools for the agent.

    Each tool is initialized with the working directory from config.

    Args:
        config: Application configuration.

    Returns:
        List of configured BaseTool instances.
    """
    cwd = str(config.working_directory)

    bash = BashTool()
    bash.default_cwd = cwd

    file_read = FileReadTool()
    file_read.default_cwd = cwd

    file_write = FileWriteTool()
    file_write.default_cwd = cwd

    file_edit = FileEditTool()
    file_edit.default_cwd = cwd

    glob_tool = GlobTool()
    glob_tool.default_cwd = cwd

    grep = GrepTool()
    grep.default_cwd = cwd

    web_fetch = WebFetchTool()
    web_search = WebSearchTool()

    return [
        bash,
        file_read,
        file_write,
        file_edit,
        glob_tool,
        grep,
        web_fetch,
        web_search,
    ]
