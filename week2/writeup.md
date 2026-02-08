# Week 2 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **TODO** \
SUNet ID: **TODO** \
Citations: **TODO**

This assignment took me about **TODO** hours to do. 


## YOUR RESPONSES
For each exercise, please include what prompts you used to generate the answer, in addition to the location of the generated response. Make sure to clearly add comments in your code documenting which parts are generated.

### Exercise 1: Scaffold a New Feature
Prompt: 
```
`week2/app/services/extract.py`에 있는 기존 `extract_action_items()` 함수를 분석하세요. 이 함수는 현재 미리 정의된 휴리스틱을 사용하여 액션 아이템을 추출합니다.

여러분의 과제는 Ollama를 활용하여 대규모 언어 모델을 통해 액션 아이템 추출을 수행하는 **LLM 기반** 대안인 `extract_action_items_llm()`을 구현하는 것입니다.

- ollama 모델은 llama3.1:8b 를 사용합니다.
- 구조화된 출력(즉, 문자열의 JSON 배열)을 생성하려면 이 문서를 참조하세요: https://ollama.com/blog/structured-outputs
``` 

Generated Code Snippets:
@see ex1.patch

### Exercise 2: Add Unit Tests
Prompt: 
```
`week2/tests/test_extract.py`에서 여러 입력(예: 글머리 기호 목록, 키워드 접두사 줄, 빈 입력)을 다루는 `extract_action_items_llm()`에 대한 단위 테스트를 작성하고 테스트를 수행해보세요.

# 처리 예제
- 글머리 기호 목록 사용 케이스 
- 키워드 접두사 줄 
- 빈 입력
- 자연어로 기술된 할일들

테스트가 정상적으로 작성되었는데도 
테스트 실패하면 extract_action_items_llm 함수를 조정하세요.
``` 

Generated Code Snippets:
@see ex2.patch


### Exercise 3: Refactor Existing Code for Clarity
Prompt: 
```
백엔드 코드의 리팩토링을 수행하세요. 특히 잘 정의된 API 계약/스키마, 데이터베이스 레이어 정리, 앱 라이프사이클/구성, 오류 처리에 중점을 두세요.

리팩토링 후에는 정상 빌드가 되는지 
테스트는 통과하는지 확인하세요
``` 

Generated/Modified Code Snippets:
```
@see 
File: app/schemas.py                                                                                                                
  Changes: New — Pydantic request models (NoteCreate, ExtractRequest, MarkDoneRequest) and response models (NoteResponse, ExtractResponse,   
    ActionItemDetail, MarkDoneResponse)                                                                                                      
  ────────────────────────────────────────                                                                                                   
  File: app/db.py                  
  Changes: Removed ensure_data_directory_exists() from get_connection() (only called in init_db()); mark_action_item_done now returns bool   
    based on rowcount; all query functions return dict instead of sqlite3.Row                                                                
  ────────────────────────────────────────                                                                                                   
  File: app/main.py                
  Changes: Moved init_db() from module-level to FastAPI lifespan context manager; removed unused imports                                     
  ────────────────────────────────────────       
  File: app/routers/notes.py                                                                                                                 
  Changes: Dict[str, Any] → Pydantic models; response_model annotations added                                                                
  ────────────────────────────────────────                                                                                                   
  File: app/routers/action_items.py                                   
  Changes: Dict[str, Any] → Pydantic models; 404 on non-existent action item; LLM errors caught and returned as 502


```


### Exercise 4: Use Agentic Mode to Automate a Small Task
Prompt: 
```
1. LLM 기반 추출을 새 엔드포인트로 통합하세요. 프론트엔드를 업데이트하여 클릭 시 새 엔드포인트를 통해 추출 프로세스를 트리거하는 "Extract LLM" 버튼을 포함하세요.

2. 모든 노트를 검색하는 마지막 엔드포인트를 노출하세요. 프론트엔드를 업데이트하여 클릭 시 노트를 가져와 표시하는 "List Notes" 버튼을 포함하세요.
``` 

Generated Code Snippets:
```
@see ex4.patch
```


### Exercise 5: Generate a README from the Codebase
Prompt: 
```
현재 코드베이스를 분석하고 잘 구조화된 `README.md` 파일을 생성하세요. README에는 최소한 다음 내용이 포함되어야 합니다:
- 프로젝트에 대한 간략한 개요
- 프로젝트 설정 및 실행 방법
- API 엔드포인트 및 기능
- 테스트 스위트 실행 지침
``` 

Generated Code Snippets:
```
README.md file
```


## SUBMISSION INSTRUCTIONS
1. Hit a `Command (⌘) + F` (or `Ctrl + F`) to find any remaining `TODO`s in this file. If no results are found, congratulations – you've completed all required fields. 
2. Make sure you have all changes pushed to your remote repository for grading.
3. Submit via Gradescope.
