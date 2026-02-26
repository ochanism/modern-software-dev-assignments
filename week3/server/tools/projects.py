"""MCP tools for NELO project management."""

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import NeloClient, NeloClientError


def register(mcp: FastMCP, client: NeloClient) -> None:
    @mcp.tool()
    async def nelo_list_projects(
        limit: int = 20,
        offset: int = 0,
        filter: str | None = None,
        sort: str | None = None,
    ) -> str:
        """NELO 프로젝트 목록을 조회합니다.

        Args:
            limit: 반환할 최대 항목 수 (1-100, 기본값: 20)
            offset: 페이지 오프셋 (기본값: 0)
            filter: 필터 조건 (예: "name:myapp,status:active")
            sort: 정렬 조건 (예: "name:asc")
        """
        params: dict[str, Any] = {"limit": limit, "offset": offset}
        if filter:
            params["filter"] = filter
        if sort:
            params["sort"] = sort

        try:
            result = await client.request("GET", "/api/v2/projects", params=params)
            return _format_projects(result)
        except NeloClientError as e:
            return str(e)

    @mcp.tool()
    async def nelo_get_project(
        project_id: int,
        include_schema: bool = False,
        include_users: bool = False,
        include_history: bool = False,
    ) -> str:
        """NELO 프로젝트 상세 정보를 조회합니다.

        Args:
            project_id: 프로젝트 ID
            include_schema: 스키마 정보 포함 여부
            include_users: 사용자 목록 포함 여부
            include_history: 변경 이력 포함 여부
        """
        try:
            result = await client.request("GET", f"/api/v2/projects/{project_id}")
            parts = [_format_project_detail(result)]

            if include_schema:
                schema = await client.request(
                    "GET", f"/api/v2/projects/{project_id}/schema"
                )
                parts.append(f"\n## 스키마\n{_format_json(schema)}")

            if include_users:
                users = await client.request(
                    "GET", f"/api/v2/projects/{project_id}/users"
                )
                parts.append(f"\n## 사용자\n{_format_json(users)}")

            if include_history:
                history = await client.request(
                    "GET", f"/api/v2/projects/{project_id}/history"
                )
                parts.append(f"\n## 변경 이력\n{_format_json(history)}")

            return "\n".join(parts)
        except NeloClientError as e:
            return str(e)

    @mcp.tool()
    async def nelo_create_project(
        name: str,
        description: str = "",
        team: str | None = None,
        platform: str = "none",
        daily_log_volume: int = 20,
        retention_days: int = 14,
        workspace_id: int | None = None,
    ) -> str:
        """NELO 프로젝트를 생성합니다.

        Args:
            name: 프로젝트 이름 (영문, 숫자, 하이픈, 언더스코어만 허용)
            description: 프로젝트 설명 (최대 255자)
            team: 팀 이름
            platform: 플랫폼 ("none", "iOS", "Android", "Windows", "Linux" 등)
            daily_log_volume: 일일 로그 용량(GB, 1-1024, 기본값: 20)
            retention_days: 로그 보관 기간(일, 기본값: 14)
            workspace_id: 워크스페이스 ID
        """
        body: dict[str, Any] = {
            "name": name,
            "description": description,
            "platform": platform,
            "dailyLogVolume": daily_log_volume,
            "retentionDays": retention_days,
        }
        if team:
            body["team"] = team
        if workspace_id is not None:
            body["workspaceId"] = workspace_id

        try:
            result = await client.request("POST", "/api/v2/projects", json_body=body)
            return f"프로젝트가 생성되었습니다.\n{_format_project_detail(result)}"
        except NeloClientError as e:
            return str(e)

    @mcp.tool()
    async def nelo_update_project(
        project_id: int,
        description: str | None = None,
        team: str | None = None,
        platform: str | None = None,
        daily_log_volume: int | None = None,
        retention_days: int | None = None,
        crash_retention_days: int | None = None,
        volume_alert_enabled: bool | None = None,
        volume_alert_threshold: int | None = None,
        enable_snapshot: bool | None = None,
        snap_retention_days: int | None = None,
        havana_enabled: bool | None = None,
    ) -> str:
        """NELO 프로젝트 설정을 변경합니다.

        변경할 필드만 지정하면 됩니다. 지정하지 않은 필드는 기존 값이 유지됩니다.

        Args:
            project_id: 프로젝트 ID (필수)
            description: 프로젝트 설명 (최대 255자)
            team: 팀 이름
            platform: 플랫폼 ("none", "iOS", "Android", "Windows", "Linux" 등)
            daily_log_volume: 일일 로그 용량(GB, 1-1024)
            retention_days: 로그 보관 기간(일)
            crash_retention_days: 크래시 메타데이터 보관 기간(일, 0-720)
            volume_alert_enabled: 용량 알림 활성화 여부
            volume_alert_threshold: 용량 알림 임계값(%, 0-100)
            enable_snapshot: 로그 스냅샷 활성화 여부
            snap_retention_days: 스냅샷 보관 기간(일)
            havana_enabled: 검색 기능 활성화 여부
        """
        field_map: dict[str, tuple[str, Any]] = {
            "description": ("description", description),
            "team": ("team", team),
            "platform": ("platform", platform),
            "dailyLogVolume": ("daily_log_volume", daily_log_volume),
            "retentionDays": ("retention_days", retention_days),
            "crashRetentionDays": ("crash_retention_days", crash_retention_days),
            "volumeAlertEnabled": ("volume_alert_enabled", volume_alert_enabled),
            "volumeAlertThreshold": ("volume_alert_threshold", volume_alert_threshold),
            "enableSnapshot": ("enable_snapshot", enable_snapshot),
            "snapRetentionDays": ("snap_retention_days", snap_retention_days),
            "havanaEnabled": ("havana_enabled", havana_enabled),
        }
        body: dict[str, Any] = {
            api_key: value
            for api_key, (_, value) in field_map.items()
            if value is not None
        }

        if not body:
            return "변경할 필드를 하나 이상 지정해주세요."

        try:
            result = await client.request(
                "PUT", f"/api/v2/projects/{project_id}", json_body=body
            )
            return f"프로젝트 {project_id} 설정이 변경되었습니다.\n{_format_project_detail(result)}"
        except NeloClientError as e:
            return str(e)


def _extract_list(data: Any) -> tuple[list[Any], int | str]:
    """Extract items list and total from NELO API response.

    Handles both {"data": {"result": [...], "total": N}} and flat list responses.
    """
    if isinstance(data, dict):
        inner = data.get("data", data)
        if isinstance(inner, dict):
            items = inner.get("result", inner.get("items", []))
            total = inner.get("total", len(items) if isinstance(items, list) else "?")
        elif isinstance(inner, list):
            items = inner
            total = len(inner)
        else:
            return [], "?"
        return items if isinstance(items, list) else [], total
    if isinstance(data, list):
        return data, len(data)
    return [], "?"


def _format_projects(data: Any) -> str:
    items, total = _extract_list(data)

    if not items:
        return "조건에 맞는 프로젝트가 없습니다."

    lines = [f"프로젝트 목록 (총 {total}개)\n"]
    for p in items:
        if isinstance(p, dict):
            pid = p.get("id", p.get("pid", "?"))
            name = p.get("name", p.get("projectName", "?"))
            status = p.get("status", "")
            lines.append(f"- [{pid}] {name} ({status})" if status else f"- [{pid}] {name}")
        else:
            lines.append(f"- {p}")
    return "\n".join(lines)


def _format_project_detail(data: Any) -> str:
    if not isinstance(data, dict):
        return str(data)
    inner = data.get("data", data)
    # Handle nested {"data": {"result": {...}}} for single-item responses
    if isinstance(inner, dict) and "result" in inner and isinstance(inner["result"], dict):
        inner = inner["result"]
    if not isinstance(inner, dict):
        return str(inner)
    lines = ["## 프로젝트 상세"]
    for key, value in inner.items():
        lines.append(f"- **{key}**: {value}")
    return "\n".join(lines)


def _format_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)
