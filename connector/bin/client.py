#!/usr/bin/env python3
"""MCP stdio client for BetterWebSearch-MCP (keyless, local).

Spawns the locally installed server (better-web-search-mcp 0.10.0, pinned)
and exposes its tools as list-tools / call-tool commands, following
/opt/muse/skills/custom-connector-setup/references/mcp-cli.md.

No credentials are involved: the server is keyless (DuckDuckGo by default).
The client never passes secrets to the child process.

Usage:
  python3 client.py list-tools [--cursor <cursor>]
  python3 client.py call-tool --name <tool> [--arguments-file <path-to-json>]
  python3 client.py call-tool --name web_search --arguments '{"query":"..."}'

Env overrides:
  BWS_SERVER_DIR   path to the npm install dir (default: ../server)
  BWS_ENABLE_BROWSER=1  allow the Playwright tier-3 fallback (default: disabled)
"""
import asyncio
import json
import os
import sys

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.types import PaginatedRequestParams
except ImportError as exc:  # pragma: no cover
    print(f"mcp SDK missing: {exc} (pip install mcp)", file=sys.stderr)
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.environ.get(
    "BWS_SERVER_DIR",
    os.path.join(os.path.dirname(HERE), "server"),
)
SERVER_ENTRY = os.path.join(
    SERVER_DIR, "node_modules", "better-web-search-mcp", "dist", "index.js"
)

ALLOWED_TOOLS = {
    "web_search",
    "web_research",
    "deep_search",
    "web_extract",
    "web_find",
    "web_news",
}


def _server_params() -> StdioServerParameters:
    env = dict(os.environ)
    # Keep the sandbox egress proxy visible to the child.
    if os.environ.get("BWS_ENABLE_BROWSER") != "1":
        env["BETTER_WEB_SEARCH_DISABLE_BROWSER"] = "true"
    return StdioServerParameters(
        command="node",
        args=[SERVER_ENTRY],
        env=env,
        cwd=SERVER_DIR,
    )


async def _list_tools(cursor=None):
    async with stdio_client(_server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            params = PaginatedRequestParams(cursor=cursor) if cursor else None
            result = await session.list_tools(params=params)
            tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "inputSchema": t.input_schema,
                }
                for t in result.tools
            ]
            print(json.dumps(
                {"tools": tools, "nextCursor": getattr(result, "next_cursor", None)},
                indent=2, ensure_ascii=False,
            ))


async def _call_tool(name, arguments):
    if name not in ALLOWED_TOOLS:
        print(f"tool not allowed: {name}", file=sys.stderr)
        sys.exit(2)
    async with stdio_client(_server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, arguments or {})
            out = {
                "isError": result.is_error,
                "content": [
                    {"type": c.type, **({"text": c.text} if hasattr(c, "text") else {})}
                    for c in result.content
                ],
            }
            print(json.dumps(out, indent=2, ensure_ascii=False))
            return 1 if result.is_error else 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "list-tools":
        cursor = None
        if "--cursor" in argv:
            cursor = argv[argv.index("--cursor") + 1]
        asyncio.run(_list_tools(cursor))
        return 0
    if cmd == "call-tool":
        if "--name" not in argv:
            print("call-tool requires --name <tool>", file=sys.stderr)
            return 2
        name = argv[argv.index("--name") + 1]
        arguments = {}
        if "--arguments" in argv:
            arguments = json.loads(argv[argv.index("--arguments") + 1])
        elif "--arguments-file" in argv:
            with open(argv[argv.index("--arguments-file") + 1], "r", encoding="utf-8") as fh:
                arguments = json.load(fh)
        return asyncio.run(_call_tool(name, arguments))
    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
