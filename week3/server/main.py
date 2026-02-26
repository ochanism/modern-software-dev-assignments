"""NELO MCP Server — entry point.

Wraps the NELO Open API with a security-first allowlist approach.
Only management APIs are exposed; all data query endpoints are blocked.

Usage:
    NELO_ACCESS_KEY_ID=... NELO_SECRET_ACCESS_KEY=... python -m server.main
"""

import logging
import sys

from mcp.server.fastmcp import FastMCP

from .client import create_client_from_env
from .tools import log_stats, projects

# All logging goes to stderr (STDIO transport requirement)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("nelo-mcp")


def create_server() -> FastMCP:
    """Create and configure the MCP server with all tools registered."""
    client = create_client_from_env()

    mcp = FastMCP(
        "NELO MCP Server",
        instructions=(
            "NELO 로그 플랫폼의 관리 API를 제공하는 MCP 서버입니다. "
            "프로젝트 조회/생성 및 로그 통계 조회가 가능합니다. "
            "보안 정책에 따라 로그 내용 조회, 검색, 다운로드 등은 차단됩니다."
        ),
    )

    # Register all tool modules
    projects.register(mcp, client)
    log_stats.register(mcp, client)

    tool_count = len(mcp._tool_manager._tools)
    logger.info("NELO MCP Server initialized with %d tools", tool_count)
    return mcp


mcp = create_server()

if __name__ == "__main__":
    mcp.run(transport="stdio")
