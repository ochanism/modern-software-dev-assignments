# NELO MCP Server

NELO Open API를 감싸는 MCP(Model Context Protocol) 서버입니다.
보안을 위해 **관리 API만 허용**하고, 로그 조회/검색/다운로드 등 데이터 접근 API는 모두 차단하는 allowlist 방식을 채택합니다.

## 사전 요구사항

- Python 3.12+
- NELO 액세스 키 (Access Key ID + Secret Access Key)

## 설치

```bash
cd week3
pip install -r requirements.txt
```

## 환경 변수

| 변수 | 필수 | 설명 |
|------|------|------|
| `NELO_ACCESS_KEY_ID` | O | NELO 액세스 키 ID |
| `NELO_SECRET_ACCESS_KEY` | O | NELO 시크릿 액세스 키 |
| `NELO_BASE_URL` | X | NELO API 기본 URL (기본값: `https://nelo.navercorp.com`) |

## 실행

```bash
cd week3
NELO_ACCESS_KEY_ID=your_key NELO_SECRET_ACCESS_KEY=your_secret python -m server.main
```

## Claude Desktop 설정

`~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "nelo": {
      "command": "python",
      "args": ["-m", "server.main"],
      "cwd": "/path/to/week3",
      "env": {
        "NELO_ACCESS_KEY_ID": "your_key",
        "NELO_SECRET_ACCESS_KEY": "your_secret"
      }
    }
  }
}
```

## MCP Inspector로 테스트

```bash
npx @modelcontextprotocol/inspector python -m server.main
```

## 도구 레퍼런스

### 1. `nelo_list_projects`

프로젝트 목록을 조회합니다.

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `limit` | int | 20 | 최대 항목 수 |
| `offset` | int | 0 | 페이지 오프셋 |
| `filter` | str | - | 필터 조건 |
| `sort` | str | - | 정렬 조건 |

**예시 질문**: "내 NELO 프로젝트 목록 보여줘"

### 2. `nelo_get_project`

프로젝트 상세 정보를 조회합니다. 스키마, 사용자, 변경이력을 선택적으로 포함합니다.

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `project_id` | int | - | 프로젝트 ID (필수) |
| `include_schema` | bool | false | 스키마 정보 포함 |
| `include_users` | bool | false | 사용자 목록 포함 |
| `include_history` | bool | false | 변경 이력 포함 |

**예시 질문**: "프로젝트 123의 상세 정보와 스키마를 보여줘"

### 3. `nelo_manage_alerts`

알림 CRUD, 활성화/비활성화, 히스토리 조회를 합니다.

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `action` | str | - | `list`, `get`, `create`, `update`, `delete`, `toggle`, `history` |
| `alert_id` | int | - | 알림 ID |
| `alert_data` | str | - | 알림 설정 JSON 문자열 |
| `enabled` | bool | - | 활성화 여부 (toggle용) |
| `limit` | int | 20 | 최대 항목 수 |
| `offset` | int | 0 | 페이지 오프셋 |
| `filter` | str | - | 필터 조건 |

**예시 질문**: "알림 목록 보여줘", "알림 42번 비활성화해줘"

### 4. `nelo_manage_issues`

이슈 조회, 상태 변경, 태그/코멘트 관리를 합니다.

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `action` | str | - | `list`, `summary`, `detail`, `stacktrace`, `change_status`, `add_tag`, `remove_tag`, `add_comment`, `delete_comment` |
| `project_id` | int | - | 프로젝트 ID (필수) |
| `issue_id` | int | - | 이슈 ID |
| `status` | str | - | 변경할 상태 |
| `comment` | str | - | 코멘트 내용 |
| `comment_id` | int | - | 삭제할 코멘트 ID |
| `tags` | str | - | 태그 JSON 문자열 |
| `limit` | int | 20 | 최대 항목 수 |
| `offset` | int | 0 | 페이지 오프셋 |
| `filter` | str | - | 필터 조건 |

**예시 질문**: "프로젝트 123의 이슈 목록 보여줘", "이슈 456의 스택트레이스 보여줘"

### 5. `nelo_manage_groups`

그룹 정보를 조회합니다 (읽기 전용).

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `action` | str | - | `list`, `list_all`, `get`, `users`, `projects`, `history` |
| `group_id` | int | - | 그룹 ID |
| `limit` | int | 20 | 최대 항목 수 |
| `offset` | int | 0 | 페이지 오프셋 |
| `filter` | str | - | 필터 조건 |

**예시 질문**: "내 그룹 목록 보여줘", "그룹 10의 멤버 보여줘"

### 6. `nelo_get_log_stats`

로그 크기/전송 통계 및 클러스터 상태를 조회합니다 (메타데이터만).

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `action` | str | - | `log_size`, `log_stat`, `cluster_health` |
| `filter` | str | - | 필터 조건 |
| `limit` | int | 20 | 최대 항목 수 |
| `offset` | int | 0 | 페이지 오프셋 |

**예시 질문**: "로그 저장 용량 보여줘", "클러스터 상태 확인해줘"

## 보안 정책

이 MCP 서버는 **default-deny** 방식으로 동작합니다:

### 허용된 API (Allowlist)
- 프로젝트 관리: 목록, 상세, 스키마, 사용자, 이력
- 알림 관리: CRUD, 활성화/비활성화, 이력
- 이슈 관리: 목록, 상세, 스택트레이스, 상태변경, 태그, 코멘트
- 그룹 조회: 목록, 상세, 사용자, 프로젝트, 이력
- 로그 통계: 크기, 전송량, 클러스터 헬스 (메타데이터만)

### 차단된 API (Blocklist)
- Search (로그 검색)
- Log (로그 내용 조회)
- Download (로그/크래시 다운로드)
- Alaska (데이터 쿼리)
- LLM (AI 기능)
- Login/OAuth (인증)
- Sign (서명)
- Metering (과금)
- Saved Search (저장된 검색)
- Aida/Cuve (데이터 분석)

### 에러 처리

| 상황 | 응답 |
|------|------|
| 환경변수 누락 | stderr 로그 + 프로세스 종료 |
| 인증 실패 (401/403) | "인증 실패. NELO 액세스 키를 확인하세요." |
| 리소스 없음 (404) | "리소스를 찾을 수 없습니다." |
| Rate limit (429) | 지수 백오프 3회 재시도 후 에러 메시지 |
| 서버 오류 (5xx) | "NELO API 서버 오류 ({status})" |
| 타임아웃 | "요청 시간이 30초를 초과했습니다." |
| 차단된 엔드포인트 | "보안 정책에 의해 허용되지 않는 작업입니다." |

## 프로젝트 구조

```
week3/
  README.md                # 이 파일
  requirements.txt         # Python 의존성
  server/
    __init__.py
    main.py                # MCP 서버 진입점
    client.py              # NeloClient (httpx, auth, retry)
    whitelist.py           # 엔드포인트 allowlist
    tools/
      __init__.py
      projects.py          # nelo_list_projects, nelo_get_project
      alerts.py            # nelo_manage_alerts
      issues.py            # nelo_manage_issues
      groups.py            # nelo_manage_groups
      log_stats.py         # nelo_get_log_stats
```
