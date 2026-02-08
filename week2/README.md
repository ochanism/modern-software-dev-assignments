# Week 2 — Action Item Extractor

텍스트(회의록, 메모 등)를 붙여넣으면 실행 가능한 액션 아이템을 추출해주는 웹 애플리케이션.
규칙 기반 파서와 LLM 기반 추출(Ollama + Llama 3.1) 두 가지 방식을 지원하며,
추출된 항목은 SQLite에 저장되어 완료 여부를 관리할 수 있다.

## 프로젝트 구조

```
week2/
├── app/
│   ├── main.py              # FastAPI 앱 진입점 (lifespan으로 DB 초기화)
│   ├── db.py                # SQLite 데이터 액세스 레이어
│   ├── schemas.py           # Pydantic 요청/응답 모델
│   ├── routers/
│   │   ├── notes.py         # /notes 엔드포인트
│   │   └── action_items.py  # /action-items 엔드포인트
│   └── services/
│       └── extract.py       # 액션 아이템 추출 로직 (규칙 기반 + LLM)
├── frontend/
│   └── index.html           # 단일 파일 HTML 프론트엔드
├── tests/
│   └── test_extract.py      # 추출 로직 테스트
└── data/                    # SQLite DB 파일 (자동 생성)
```

## 설정 및 실행

### 사전 요구사항

- Python 3.10+
- [Poetry](https://python-poetry.org/)
- [Ollama](https://ollama.com/) (LLM 추출 기능 사용 시)

### 설치

```bash
# 프로젝트 루트(assignments/)에서
poetry install
```

### Ollama 모델 준비 (LLM 추출용)

```bash
ollama pull llama3.1:8b
```

### 서버 실행

```bash
poetry run uvicorn week2.app.main:app --reload
```

브라우저에서 http://localhost:8000 으로 접속하면 프론트엔드를 사용할 수 있다.

## API 엔드포인트

### Notes

| Method | Path | 설명 |
|--------|------|------|
| `GET` | `/notes` | 모든 노트 목록 조회 (최신순) |
| `POST` | `/notes` | 새 노트 생성 |
| `GET` | `/notes/{note_id}` | 단일 노트 조회 |

**POST /notes** 요청 바디:
```json
{ "content": "회의 메모 내용..." }
```

### Action Items

| Method | Path | 설명 |
|--------|------|------|
| `POST` | `/action-items/extract` | 규칙 기반으로 액션 아이템 추출 |
| `POST` | `/action-items/extract-llm` | LLM(Llama 3.1)으로 액션 아이템 추출 |
| `GET` | `/action-items` | 모든 액션 아이템 목록 조회 |
| `GET` | `/action-items?note_id=1` | 특정 노트의 액션 아이템 조회 |
| `POST` | `/action-items/{id}/done` | 액션 아이템 완료/미완료 토글 |

**POST /action-items/extract** 및 **/extract-llm** 요청 바디:
```json
{ "text": "- DB 설정\n- API 구현", "save_note": true }
```

**POST /action-items/{id}/done** 요청 바디:
```json
{ "done": true }
```

### 자동 생성 문서

서버 실행 후 아래 경로에서 대화형 API 문서를 확인할 수 있다:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 테스트

```bash
# 규칙 기반 추출 테스트만 실행
poetry run python -m pytest week2/tests/test_extract.py -v -k "not llm"

# LLM 테스트 포함 전체 실행 (Ollama 실행 필요)
poetry run python -m pytest week2/tests/test_extract.py -v
```
