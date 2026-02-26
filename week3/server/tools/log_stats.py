"""MCP tool for NELO log statistics and cluster health (metadata only)."""

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import NeloClient, NeloClientError


def register(mcp: FastMCP, client: NeloClient) -> None:
    @mcp.tool()
    async def nelo_get_log_stats(
        action: str,
        filter: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> str:
        """NELO 로그 통계 및 클러스터 헬스를 조회합니다 (메타데이터만, 로그 내용 없음).

        Args:
            action: 수행할 작업. "log_size" | "log_stat" | "cluster_health"
            filter: 필터 조건 (예: "pid:12345")
            limit: 최대 항목 수
            offset: 페이지 오프셋
        """
        try:
            match action:
                case "log_size":
                    return await _log_size(client, filter, limit, offset)
                case "log_stat":
                    return await _log_stat(client, filter, limit, offset)
                case "cluster_health":
                    return await _cluster_health(client)
                case _:
                    return (
                        f"지원하지 않는 action입니다: {action}. "
                        "사용 가능: log_size, log_stat, cluster_health"
                    )
        except NeloClientError as e:
            return str(e)


async def _log_size(
    client: NeloClient, filter: str | None, limit: int, offset: int
) -> str:
    params: dict[str, Any] = {"limit": limit, "offset": offset}
    if filter:
        params["filter"] = filter
    result = await client.request("GET", "/api/v2/logSize", params=params)
    return _format_json(result)


async def _log_stat(
    client: NeloClient, filter: str | None, limit: int, offset: int
) -> str:
    params: dict[str, Any] = {"limit": limit, "offset": offset}
    if filter:
        params["filter"] = filter
    result = await client.request("GET", "/api/v2/logStat", params=params)
    return _format_json(result)


async def _cluster_health(client: NeloClient) -> str:
    result = await client.request("GET", "/api/v2/health/clusters")
    return _format_json(result)


def _format_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)
