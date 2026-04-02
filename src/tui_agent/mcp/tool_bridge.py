"""Bridge MCP tools to LangChain BaseTool instances."""

from __future__ import annotations

import asyncio
import json
from typing import Any, Optional, Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field, create_model

from tui_agent.mcp.client import MCPManager


def _build_pydantic_model(tool_def: dict[str, Any]) -> Type[BaseModel]:
    """Build a Pydantic model from an MCP tool's input_schema.

    Args:
        tool_def: Tool definition with 'name' and 'input_schema'.

    Returns:
        A dynamically-created Pydantic model class.
    """
    schema = tool_def.get("input_schema", {})
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    fields: dict[str, Any] = {}
    for prop_name, prop_def in properties.items():
        prop_type = prop_def.get("type", "string")
        description = prop_def.get("description", "")

        # Map JSON schema types to Python types
        type_map = {
            "string": str,
            "integer": int,
            "number": float,
            "boolean": bool,
            "array": list,
            "object": dict,
        }
        python_type = type_map.get(prop_type, str)

        if prop_name in required:
            fields[prop_name] = (python_type, Field(description=description))
        else:
            fields[prop_name] = (
                Optional[python_type],
                Field(default=None, description=description),
            )

    if not fields:
        # Tool takes no arguments
        fields["_placeholder"] = (
            Optional[str],
            Field(default=None, description="No arguments needed"),
        )

    model_name = f"MCPInput_{tool_def['name'].replace('-', '_').replace('.', '_')}"
    return create_model(model_name, **fields)


class MCPToolWrapper(BaseTool):
    """Wraps an MCP tool as a LangChain BaseTool."""

    name: str = ""
    description: str = ""
    mcp_server: str = ""
    mcp_tool_name: str = ""
    mcp_manager: Any = None  # MCPManager instance

    class Config:
        arbitrary_types_allowed = True

    def _run(self, **kwargs: Any) -> str:
        """Sync execution — runs async in a new event loop."""
        # Remove placeholder arg if present
        kwargs.pop("_placeholder", None)
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(self._arun(**kwargs))
        finally:
            loop.close()

    async def _arun(self, **kwargs: Any) -> str:
        """Async execution — calls the MCP tool."""
        kwargs.pop("_placeholder", None)
        if self.mcp_manager is None:
            return "Error: MCP manager not available"
        return await self.mcp_manager.call_tool(self.name, kwargs)


def create_mcp_tools(mcp_manager: MCPManager) -> list[BaseTool]:
    """Create LangChain tools from all connected MCP server tools.

    Args:
        mcp_manager: Connected MCPManager instance.

    Returns:
        List of LangChain BaseTool wrappers for MCP tools.
    """
    tools: list[BaseTool] = []

    for tool_def in mcp_manager.get_all_tools():
        full_name = tool_def["full_name"]
        description = tool_def.get("description", f"MCP tool: {tool_def['name']}")
        server = tool_def["server"]

        # Build input schema
        try:
            args_schema = _build_pydantic_model(tool_def)
        except Exception:
            args_schema = None

        tool = MCPToolWrapper(
            name=full_name,
            description=f"[MCP:{server}] {description}",
            mcp_server=server,
            mcp_tool_name=tool_def["name"],
            mcp_manager=mcp_manager,
        )
        if args_schema:
            tool.args_schema = args_schema

        tools.append(tool)

    return tools
