"""End-to-end check: MCP stdio server -> Blender addon socket."""

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = os.environ.get(
    "MCP_BLENDER_BIN",
    os.path.expanduser("~/tools/mcp-for-blender/bin/mcp-for-blender"),
)


async def main():
    params = StdioServerParameters(command=SERVER, args=[])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print("TOOL_COUNT", len(names))
            print("TOOLS", ", ".join(names))
            result = await session.call_tool("get_scene_info", {})
            text = result.content[0].text if result.content else "<no content>"
            print("GET_SCENE_INFO", text[:400].replace("\n", " "))


sys.exit(asyncio.run(main()))
