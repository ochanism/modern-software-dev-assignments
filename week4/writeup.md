# Week 4 Write-up

## SUBMISSION DETAILS

Name: **권오찬** \
SUNet ID: **N/A (NELO team)** \
Citations: Claude Code Best Practices (https://code.claude.com/docs/en/best-practices), SubAgents Docs (https://docs.anthropic.com/en/docs/claude-code/sub-agents)

This assignment took me about **3** hours to do.


## YOUR RESPONSES

### Automation #1: CLAUDE.md + TDD Slash Command

a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> Inspired by the Claude Code Best Practices guide, specifically the sections on "Explore first, then plan, then code" and "Write an effective CLAUDE.md". The guide emphasizes that CLAUDE.md should include Bash commands Claude can't guess, code style rules, and testing instructions — exactly what we implemented. The TDD slash command draws from the "Give Claude a way to verify its work" principle: providing tests as the verification mechanism.

b. Design of each automation, including goals, inputs/outputs, steps
> **CLAUDE.md** (`week4/CLAUDE.md`): A project guidance file automatically loaded by Claude Code at session start. Contains project structure, safe commands (`make test`, `make format`, `make lint`), workflow rules (write tests first, format after changes), and code style conventions (SQLAlchemy 2.0, Pydantic v2). Goal: eliminate repetitive instructions and prevent common mistakes.
>
> **TDD Slash Command** (`.claude/commands/tdd.md`): Invoked via `/tdd <feature description>`. Executes a strict RED-GREEN-IMPROVE cycle:
> 1. RED: Analyze the feature, write failing tests in `backend/tests/`, run `make test` to confirm failure
> 2. GREEN: Implement minimal code (schemas → models → routers → services), run `make test` to confirm pass
> 3. IMPROVE: Run `make format` → `make lint` → `make test` for final verification
> 4. Report: List modified files, test cases added, final pass/fail count
>
> Input: Natural language feature description via `$ARGUMENTS`. Output: Implemented feature with passing tests, formatted and linted code.

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> **CLAUDE.md**: Automatically loaded — no action needed. Verify with `cat week4/CLAUDE.md`.
>
> **TDD Command**: Inside Claude Code, run:
> ```
> /tdd Add PUT /notes/{id} endpoint for updating notes
> ```
> Expected output: Claude writes tests first, confirms they fail, implements the endpoint, confirms all tests pass, runs format/lint.
>
> Rollback: All changes are tracked by git. Run `git diff` to review, `git checkout -- .` to revert if needed.

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before**: Developer manually creates test file, writes test cases, switches to implementation files, edits schemas/routers/models, manually runs `make test`, manually runs `make format`, manually runs `make lint`. Each step requires context switching and remembering the correct order. ~15-30 minutes per feature.
>
> **After**: Developer types `/tdd <description>` and Claude executes the entire TDD cycle automatically in the correct order, with verification at each step. ~3-5 minutes per feature. The CLAUDE.md ensures Claude follows project conventions without being reminded each time.

e. How you used the automation to enhance the starter application
> Used `/tdd` workflow to implement TASKS #5 (Notes PUT/DELETE endpoints) and TASKS #6 (request validation). The TDD command first wrote tests for `PUT /notes/{id}` (happy path, partial update, not found), `DELETE /notes/{id}` (happy path, not found), and validation (empty title, missing fields, title too long). Then it implemented `NoteUpdate` schema with validators, added the endpoints to `notes.py` router, and verified all 20 tests pass with clean format/lint.


### Automation #2: SubAgents (TestAgent + CodeAgent)

a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> Directly inspired by the SubAgents documentation and the assignment's own Example 1 (TestAgent + CodeAgent). The Best Practices guide's section on "Use subagents for investigation" highlights that subagents run in separate context windows, keeping concerns isolated. We applied this to separate test-writing from implementation — each agent has a focused role and doesn't get distracted by the other's concerns.

b. Design of each automation, including goals, inputs/outputs, steps
> **TestAgent** (`.claude/agents/test-agent.md`): A QA specialist configured with `Read, Write, Edit, Bash, Glob, Grep` tools. Its sole job is writing pytest tests using the `client` fixture from `conftest.py`. It covers happy paths, edge cases (empty input, not found), and error cases (400, 404, 422). It never writes implementation code.
>
> **CodeAgent** (`.claude/agents/code-agent.md`): A backend engineer configured with the same tools. Its sole job is making failing tests pass. It follows the implementation order: `schemas.py` → `models.py` → `routers/` → `services/`. It never modifies test files.
>
> **Workflow**:
> 1. TestAgent writes failing tests for a feature → runs `make test` → reports failures
> 2. CodeAgent reads the failing tests → implements minimal code → runs `make test` → confirms pass
> 3. CodeAgent runs `make format` → `make lint` → final `make test`
> 4. TestAgent does a final verification pass

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> Inside Claude Code:
> ```
> Use the test-agent to write tests for extract_tags function that parses #hashtags from text
> ```
> Then:
> ```
> Use the code-agent to implement the extract_tags function to pass the tests
> ```
> Expected: TestAgent produces test cases in `test_extract.py`, CodeAgent adds `extract_tags()` to `extract.py` with regex-based tag parsing.
>
> Safety: Each agent operates in its own context. TestAgent cannot modify production code, CodeAgent cannot modify tests. This separation prevents accidental overwrites.

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before**: One developer writes both tests and implementation, often biased toward making their own code pass rather than testing edge cases thoroughly. Test coverage tends to be shallow because the same person knows the implementation shortcuts.
>
> **After**: Dedicated TestAgent thinks purely from a QA perspective — it generates edge cases (empty input, duplicates, special characters) that a developer-implementor might skip. CodeAgent focuses purely on making tests pass with minimal code. The separation enforces discipline and improves test quality.

e. How you used the automation to enhance the starter application
> Used TestAgent + CodeAgent to implement TASKS #4 (extract logic improvement). TestAgent wrote 7 test cases for `extract_tags()`: basic tag extraction, empty input, no tags, duplicate handling, and special characters in tags. CodeAgent implemented the function using regex (`#([\w-]+)`) with deduplication. The result: `extract.py` grew from 3 lines to 16 lines, with comprehensive test coverage for the new functionality. Also used the agents to add validation tests for action items (empty description, missing fields, complete not-found).


### *(Optional) Automation #3: Docs Sync Slash Command*

a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> Inspired by assignment Example 2 (Docs sync) and TASKS #7 (Docs drift check). The Best Practices guide emphasizes "Give Claude a way to verify its work" — in this case, the OpenAPI spec serves as the source of truth that docs are verified against.

b. Design of each automation, including goals, inputs/outputs, steps
> **Docs Sync** (`.claude/commands/docs-sync.md`): Invoked via `/docs-sync`. Starts the FastAPI server, fetches `/openapi.json`, generates a structured `docs/API.md` with all endpoints, request/response schemas, and status codes. If `API.md` already exists, it reports what changed. Goal: keep documentation in sync with actual API, eliminating manual drift.

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> Inside Claude Code:
> ```
> /docs-sync
> ```
> Expected: Server starts on port 8111, OpenAPI spec is fetched, `docs/API.md` is generated/updated with all endpoints documented, server stops. Output includes endpoint count and any changes detected.

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before**: Developer manually inspects routes, writes API.md by hand, forgets to update when endpoints change. Documentation drifts from reality over time.
>
> **After**: One command regenerates docs from the actual OpenAPI spec. Run after any API change to guarantee docs match reality. Zero drift.

e. How you used the automation to enhance the starter application
> Ran `/docs-sync` after implementing the new PUT/DELETE endpoints to generate `docs/API.md`. The resulting document covers all 10 endpoints with request/response schemas, replacing the placeholder `docs/TASKS.md` as the project's API reference.
