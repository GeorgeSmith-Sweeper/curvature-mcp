#!/usr/bin/env python3
"""
MCP Server for Curvature - OpenStreetMap road curvature analysis

This server exposes curvature analysis capabilities as tools for LLMs through
the Model Context Protocol (MCP).

Usage:
    python -m mcp_server.server

Or add to Claude Code's .claude/mcp.json configuration.
"""

import json
import logging
import sys
from typing import Any

from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.types as mcp_types

from mcp_server.tools import ALL_TOOLS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger(__name__)

# Initialize MCP Server
server = Server(name="curvature-mcp")

@server.list_tools()
def list_tools() -> list[Tool]:
    """List all available curvature analysis tools"""
    logger.info(f"Listing {len(ALL_TOOLS)} available tools")
    return [tool.definition() for tool in ALL_TOOLS]

@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[mcp_types.TextContent]:
    """Execute a curvature analysis tool by name with the given arguments"""
    logger.info(f"Calling tool: {name} with args: {arguments}")

    # Find the tool
    tool = None
    for t in ALL_TOOLS:
        if t.name == name:
            tool = t
            break

    if not tool:
        error_msg = f"Unknown tool: {name}"
        logger.error(error_msg)
        return [TextContent(type="text", text=json.dumps({"error": error_msg}))]

    # Execute the tool
    try:
        result = await tool.execute(arguments)
        logger.info(f"Tool {name} executed successfully")
        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        error_msg = f"Error executing tool {name}: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return [TextContent(
            type="text",
            text=json.dumps({
                "status": "error",
                "error": str(e),
                "tool": name
            }, indent=2)
        )]

async def main():
    """Run the MCP server using stdio transport"""
    logger.info("Starting Curvature MCP Server")
    logger.info(f"Available tools: {[t.name for t in ALL_TOOLS]}")

    # Import and run stdio server
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        logger.info("Curvature MCP Server running via stdio")
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)
