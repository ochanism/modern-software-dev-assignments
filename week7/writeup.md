# Week 7 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## Instructions

Fill out all of the `TODO`s in this file.

## Submission Details

Name: **Ochan Kwon** \
SUNet ID: **ochan** \
Citations: **Claude Code (Anthropic) for AI-driven implementation and multi-perspective code review**

This assignment took me about **3** hours to do.


## Task 1: Add more endpoints and validations
a. Links to relevant commits/issues
> - PR (internal): https://oss.navercorp.com/nelo/modern-software-dev-assignments/pull/5
> - PR (GitHub): https://github.com/ochanism/modern-software-dev-assignments/pull/1
> - Branch: `ochan/week7/task-1`

b. PR Description
> Added `DELETE /notes/{note_id}` and `DELETE /action-items/{item_id}` endpoints returning 204 on success, 404 if not found. Added `GET /notes/{note_id}/action-items` to extract action items from a note's content using the existing extract service. Strengthened input validation with Pydantic `field_validator`: title (1-200 chars, stripped), content (non-empty), description (1-500 chars, stripped). Replaced deprecated `class Config` with `ConfigDict`. **24 tests passed** covering DELETE, validation errors, whitespace stripping, and extraction.

c. Graphite Diamond generated code review
> **"Graphite found no issues."** — Graphite Diamond did not flag any concerns for this PR. No comments were generated.

## Task 2: Extend extraction logic
a. Links to relevant commits/issues
> - PR (internal): https://oss.navercorp.com/nelo/modern-software-dev-assignments/pull/6
> - PR (GitHub): https://github.com/ochanism/modern-software-dev-assignments/pull/2
> - Branch: `ochan/week7/task-2`

b. PR Description
> Completely rewrote `extract.py` with structured regex-based extraction. Added new prefixes (FIXME, HACK, NOTE, BUG, URGENT), bracket patterns ([TODO], [FIXME]), and @-mention patterns (@todo, @action). Extracts metadata: priority from (P1)/(P2)/(P3) and !/!! suffixes, assignee from @username, deadline from "by/due YYYY-MM-DD". Returns frozen `ExtractedItem` dataclass instead of plain strings. Added backward-compatible `extract_action_items_simple()`. Added `POST /notes/extract` endpoint with structured response. **34 tests passed** across 10 test classes.

c. Graphite Diamond generated code review
> **"Graphite found no issues."** — Graphite Diamond did not flag any concerns for this PR. No comments were generated.

## Task 3: Try adding a new model and relationships
a. Links to relevant commits/issues
> - PR (internal): https://oss.navercorp.com/nelo/modern-software-dev-assignments/pull/7
> - PR (GitHub): https://github.com/ochanism/modern-software-dev-assignments/pull/3
> - Branch: `ochan/week7/task-3`

b. PR Description
> Added a `Tag` model (name unique, color optional hex) with a many-to-many relationship to `Note` via `note_tags` association table with CASCADE deletes. Full CRUD endpoints for tags (`GET/POST/PATCH/DELETE /tags/`), note-tag associations (`POST/DELETE /notes/{id}/tags`), and reverse query (`GET /tags/{id}/notes`). Updated `NoteRead` schema to include nested `tags` list. Used `selectin` loading to avoid N+1 queries. **26 tests passed** covering CRUD, uniqueness constraints (409), associations, bidirectional queries, and 404 errors.

c. Graphite Diamond generated code review
> **"Graphite found no issues."** — Graphite Diamond did not flag any concerns for this PR. No comments were generated.

## Task 4: Improve tests for pagination and sorting
a. Links to relevant commits/issues
> - PR (internal): https://oss.navercorp.com/nelo/modern-software-dev-assignments/pull/8
> - PR (GitHub): https://github.com/ochanism/modern-software-dev-assignments/pull/4
> - Branch: `ochan/week7/task-4`

b. PR Description
> Added 30 comprehensive tests for pagination and sorting across both Notes and ActionItems. Coverage includes: Notes pagination (8 tests — default, limit, skip, combined, boundary cases), Notes sorting (7 tests — title/id/created_at asc/desc, invalid field fallback), Notes search+pagination (3 tests), ActionItems pagination (4 tests), ActionItems sorting (4 tests), and ActionItems filter+pagination (4 tests — completed filter with limit/sort, combined params). Used sequential naming (`Note 000`, `Item 001`) for deterministic sort verification. **33 tests passed** (3 existing + 30 new).

c. Graphite Diamond generated code review
> **"Graphite found no issues."** — Graphite Diamond did not flag any concerns for this PR. No comments were generated.

## Brief Reflection

a. The types of comments you typically made in your manual reviews (e.g., correctness, performance, security, naming, test gaps, API shape, UX, docs).

> My manual review naturally gravitates toward **business logic correctness** and **algorithm design** — areas where I have strong intuition from years of backend development in Java and Go. I can quickly spot logical errors, API design inconsistencies, and architectural concerns.
>
> However, my review has clear blind spots:
> - **Security**: I rarely catch input validation gaps, injection risks, or authorization issues unless they are obvious. I'd normally rely on static analysis tools rather than manual inspection.
> - **Python-specific patterns**: Since I don't use Python at a production level, I miss Pydantic best practices (e.g., `ConfigDict` vs deprecated `class Config`), SQLAlchemy query optimization patterns, and Pythonic idioms. In Java or Go, I would have caught far more framework-specific issues.
> - **Test code**: I typically don't review test code manually. I rely on SonarQube coverage reports to confirm adequate coverage and move on. Test quality (determinism, edge cases, assertion depth) is not something I routinely inspect.
> - **Performance**: I check for obvious N+1 queries and unnecessary computation, but I don't systematically audit every endpoint for performance under load.
>
> **Time**: Each PR took me ~10 minutes for a thorough manual review, and I can only review sequentially (no parallelism).

b. A comparison of **your** comments vs. **Graphite's** AI-generated comments for each PR.

> This is the most striking finding: **Graphite Diamond found zero issues across all 4 PRs**, while a multi-perspective Claude review found 18 CRITICAL/HIGH issues, 23 MEDIUM issues, and 17 LOW issues across the same PRs.
>
> | PR | My Review (Human) | Claude AI Review | Graphite Diamond |
> |----|-------------------|-----------------|-----------------|
> | #1 (DELETE + validation) | Business logic OK, didn't catch validator duplication or security gaps | 4 CRITICAL, 5 MEDIUM, 4 LOW (null safety, dynamic sort injection, content size limit, validator DRY) | No issues |
> | #2 (Extraction) | Regex logic seems correct, didn't validate date format edge cases | 5 CRITICAL, 6 MEDIUM, 4 LOW (date validation, input size, priority ambiguity, backward compat risk) | No issues |
> | #3 (Tag model) | Schema design looks reasonable, missed race condition in duplicate check | 5 CRITICAL, 6 MEDIUM, 4 LOW (TOCTOU race, missing input validation, selectin overhead, pagination gap) | No issues |
> | #4 (Tests) | Coverage seems adequate based on test count | 4 CRITICAL, 6 MEDIUM, 5 LOW (timestamp determinism, weak assertions, missing edge cases) | No issues |
>
> **Key insight**: Graphite appears to focus on catching "obvious bugs" — syntax errors, clear logic flaws, known vulnerability patterns. When code is syntactically correct and follows basic patterns, it passes. Claude's multi-perspective approach (correctness reviewer + security reviewer + testing reviewer) catches deeper design issues, but these are also less likely to be show-stopping bugs.

c. When the AI reviews were better/worse than yours (cite specific examples)

> **AI was significantly better in these areas:**
>
> 1. **Security** (PR #1, #3): Claude flagged dynamic `getattr()` sort patterns as injection risks and missing auth on DELETE endpoints. I would not have caught these — security review is my weakest area and I rely on tools like SonarQube for this.
>
> 2. **Python-specific patterns** (PR #1): Claude identified Pydantic validator duplication (~28 lines of identical code between `NoteCreate` and `NotePatch`) and recommended extracting shared validators. As a non-Python expert, I wouldn't have known the idiomatic refactoring pattern.
>
> 3. **Test quality analysis** (PR #4): Claude pointed out that `test_sort_by_created_at_asc` relies on timestamp ordering from sequential inserts, which may produce identical timestamps with fast SQLite writes. I never review test code to this depth — I would have just checked the coverage report.
>
> 4. **Edge case discovery** (PR #2): Claude caught that the deadline regex accepts invalid dates like `2025-99-99` since `\d{4}-\d{2}-\d{2}` has no calendar validation. This is a subtle correctness issue that I likely would have missed because the regex "looks correct."
>
> 5. **Parallelism** (all PRs): Claude reviewed 4 PRs concurrently with 3 reviewers each (12 parallel review streams), completing all reviews in ~15 minutes total. I would need ~40 minutes sequentially.
>
> **AI was worse in these areas:**
>
> 1. **False positives**: Some findings were overly cautious. For example, flagging "no authentication on DELETE" is valid for production but irrelevant for a course assignment with SQLite. A human reviewer understands scope better.
>
> 2. **Business context**: If these endpoints were part of a larger system, I could evaluate whether the Tag model design aligns with existing patterns, whether the extraction logic matches actual user behavior, or whether pagination defaults make sense for the UI. AI reviews in isolation from the product context.
>
> 3. **Graphite found nothing useful**: As an AI tool, Graphite Diamond added zero value to this review cycle. The "no issues" response provides no actionable feedback and could create false confidence. A human reviewer would never submit a blank review.

d. Your comfort level trusting AI reviews going forward and any heuristics for when to rely on them.

> **Comfort level: Medium-High — as a complement, not a replacement.**
>
> After this exercise, I see AI code review as most valuable in a **layered approach**:
>
> | Layer | Tool | Role |
> |-------|------|------|
> | 1 (Automated) | Linters, SonarQube | Formatting, coverage, known patterns |
> | 2 (AI Review) | Claude / Graphite | Security, edge cases, language-specific patterns, test quality |
> | 3 (Human Review) | Peer developer | Business logic alignment, architecture decisions, domain knowledge |
>
> **Heuristics for when to rely on AI reviews:**
>
> - ✅ **Trust AI for**: Security surface analysis, input validation gaps, framework-specific anti-patterns, test coverage gaps, code style consistency, identifying DRY violations
> - ✅ **Especially valuable when**: Reviewing code in unfamiliar languages (like Python for me), reviewing test code (which humans often skip), and when review throughput is a bottleneck
> - ⚠️ **Verify with human for**: Architectural alignment, business logic correctness, scope/priority judgments, false positive filtering
> - ❌ **Don't trust AI alone for**: "No issues found" — as demonstrated by Graphite, a clean AI review does NOT mean the code is problem-free
>
> **The strongest insight from Week 7**: AI review's greatest value is **complementing human blind spots**, not replacing human judgment. For me personally, AI catches what I miss (Python patterns, security, test quality), and I catch what AI misses (business context, scope appropriateness, architecture fit). The combination is strictly better than either alone.
>
> As Mihail Eric said in the lecture: *"Code review is more important now than ever with AI coding systems"* — and I'd add that **the reviewer's self-awareness of their own blind spots** determines how much value they extract from AI-assisted review tools.
