"""
mcp_server/server.py
=====================
A real Model Context Protocol (MCP) server exposing this platform's tools
(file_reader, directory_lister, code_search, project_generator,
dependency_analyzer, documentation_search, terminal_runner) so that ANY
MCP-compatible client (Claude Desktop, an ADK agent, another IDE) can
discover and invoke them -- not just this repo's own agents.

NOTE: this local package is named `mcp_server` (not `mcp`) specifically to
avoid shadowing the third-party `mcp` SDK package (pip install mcp) that is
imported below.

Run standalone:
    python -m mcp_server.server

Configure in an MCP client (e.g. Claude Desktop config.json):
    {
      "mcpServers": {
        "ai-software-team": {
          "command": "python",
          "args": ["-m", "mcp_server.server"],
          "cwd": "/path/to/ai-software-team"
        }
      }
    }

Internally, agents in this project call tools/mcp_tools.py directly (in
process, for speed and simplicity within a single pipeline run) -- this
server is what makes those same tools available OUTSIDE the process too,
fulfilling the "MCP Server" capstone requirement for real interoperability.
"""
from __future__ import annotations

import asyncio
import json
from typing import Any, Dict

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from tools.mcp_tools import TOOL_REGISTRY, ToolExecutionError

app = Server("ai-software-team-mcp")

# --------------------------------------------------------------------------- #
# Tool schema definitions (what MCP clients see when they "list tools")
# --------------------------------------------------------------------------- #
_TOOL_SCHEMAS = [
    Tool(
        name="file_reader",
        description="Read a text file from the project sandbox.",
        inputSchema={"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
    ),
    Tool(
        name="directory_lister",
        description="List files/directories under a given path.",
        inputSchema={"type": "object", "properties": {"path": {"type": "string"}}},
    ),
    Tool(
        name="code_search",
        description="Regex-search Python source files under a path.",
        inputSchema={"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"}}, "required": ["pattern"]},
    ),
    Tool(
        name="project_generator",
        description="Write a list of generated files to an output directory.",
        inputSchema={
            "type": "object",
            "properties": {
                "output_dir": {"type": "string"},
                "files": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["output_dir", "files"],
        },
    ),
    Tool(
        name="dependency_analyzer",
        description="Analyze a requirements.txt for unpinned/risky dependencies.",
        inputSchema={"type": "object", "properties": {"requirements_text": {"type": "string"}}, "required": ["requirements_text"]},
    ),
    Tool(
        name="documentation_search",
        description="Search a curated best-practices knowledge base.",
        inputSchema={"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    ),
    Tool(
        name="terminal_runner",
        description="Run a (simulated/mocked) shell command safely -- no real execution.",
        inputSchema={"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
    ),
]


@app.list_tools()
async def list_tools() -> list[Tool]:
    return _TOOL_SCHEMAS


@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> list[TextContent]:
    """Dispatch an MCP tool call to the matching Python implementation."""
    handler = TOOL_REGISTRY.get(name)
    if handler is None:
        return [TextContent(type="text", text=json.dumps({"ok": False, "error": f"Unknown tool '{name}'"}))]
    try:
        result = handler(**arguments)
    except ToolExecutionError as exc:
        result = {"ok": False, "error": str(exc)}
    except TypeError as exc:
        result = {"ok": False, "error": f"Invalid arguments for '{name}': {exc}"}
    return [TextContent(type="text", text=json.dumps(result, indent=2))]


async def _main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(_main())
