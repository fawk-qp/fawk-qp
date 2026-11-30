# CampusMind Offline Search CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an English offline interactive chunk-search CLI with filters, dry-run support, and meaningful deterministic local ranking.

**Architecture:** Keep the CLI independent of settings, database, Telegram, and LLM imports. Filter JSONL rows before deterministic lexical ranking over a bundled English demo corpus; reuse only lightweight provider utilities if they add value.

**Tech Stack:** Python 3.11+, argparse, unittest, JSONL, existing in-memory provider interfaces.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Work only in `D:\Projects\campusmind` on `master`.
- Root README, CLI labels/output, new sample data, tests, and commits are English.
- No `.env`, PostgreSQL, Gemini/OpenAI key, Telegram session, or network is required.
- Do not import `app.api.deps`, `app.core.config`, `app.db.session`, or `app.services.rag`.
- Never print or stage `.env` or `*.session*` contents.

## Review Focus

- Malformed JSONL, missing required `id`/`text`, and duplicate IDs must produce actionable errors with line numbers; pin in Task 1.
- Missing metadata keys and scalar/list filter values must have deterministic behavior; pin in Task 2.
- Empty queries, zero/negative limits, NaN thresholds, and EOF must not hang or crash; pin in Tasks 2–3.
- Explicitly missing corpus paths must fail while the omitted path uses the bundled demo; pin in Task 1.
- Interactive mode must never be used as a CI smoke test without scripted stdin; Task 3 supplies input and EOF cases.

---

### Task 1: Corpus Loading and English Demo Data

**Files:**
- Create: `scripts/search_cli.py`
- Create: `examples/search_corpus.jsonl`
- Create: `tests/test_search_cli.py`

**Interfaces:**
- Produces: `DEFAULT_CORPUS: Path`, `load_corpus(path: Path | None = None) -> list[dict[str, Any]]`.
- Rows require unique nonempty string `id` and nonempty string `text`; other keys are metadata.

- [ ] **Step 1: Write failing loader tests**

Cover omitted path fallback, explicit existing JSONL, blank lines, Unicode, missing explicit path, malformed JSON with line number, missing/empty `id` or `text`, and duplicate IDs.

- [ ] **Step 2: Run loader tests and verify failure**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_search_cli -v`
Expected: FAIL because the module/interface is absent.

- [ ] **Step 3: Implement loader and demo corpus**

Add at least six English study-related chunks with varied `chat_id`, `category`, `is_useful`, and `message_ids` metadata. Use only stdlib JSON/path handling and descriptive `ValueError` messages.

- [ ] **Step 4: Run loader tests**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_search_cli -v`
Expected: loader tests PASS.

### Task 2: Filters, Lexical Ranking, and Result Formatting

**Files:**
- Modify: `scripts/search_cli.py`
- Modify: `tests/test_search_cli.py`

**Interfaces:**
- Produces: `parse_filters(values: list[str]) -> dict[str, str]`.
- Produces: `row_matches(row: dict[str, Any], filters: dict[str, str]) -> bool`.
- Produces: `rank_chunks(rows: list[dict[str, Any]], query: str, limit: int = 3, min_score: float = 0.0) -> list[dict[str, Any]]` returning `id`, `score`, and `payload`.
- Produces: `format_hit(hit: dict[str, Any], rank: int, full: bool = False) -> str`.

- [ ] **Step 1: Write failing filter/ranking/formatting tests**

Assert repeatable `KEY=VALUE` parsing, invalid filter rejection, AND semantics, case-insensitive scalar matching, list membership, missing-key rejection, lexical relevance ordering, deterministic ID tie-breaking, score thresholds, limit validation, metadata display, truncation, and `--full` equivalent untruncated output.

- [ ] **Step 2: Run tests and verify failure**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_search_cli -v`
Expected: FAIL on the new interfaces.

- [ ] **Step 3: Implement pure search helpers**

Tokenize case-insensitively, rank by query-token coverage with a phrase bonus, and use chunk ID as a deterministic tie-breaker. Keep ranking lexical and document that it is not production semantic retrieval. Exclude private/vector-only fields from display.

- [ ] **Step 4: Run helper tests**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_search_cli -v`
Expected: all helper tests PASS.

### Task 3: One-Shot, Dry-Run, and Interactive CLI

**Files:**
- Modify: `scripts/search_cli.py`
- Modify: `tests/test_search_cli.py`

**Interfaces:**
- Produces: `main(argv: list[str] | None = None) -> int`.
- Flags: repeatable `--query`, `--interactive`, repeatable `--filter`, `--corpus`, `--limit`, `--min-score`, `--full`, `--dry-run`.
- REPL commands: `help`, `limit N`, `full`, `quit`, `exit`; EOF exits cleanly.

- [ ] **Step 1: Write failing CLI tests**

Capture stdout/stderr and patch stdin. Test query output, multiple queries, dry-run counts without stdin, filtered dry-run, no matching rows exit `2`, invalid arguments exit `2`, scripted `help`/`limit`/`full`/query/`quit`, immediate EOF, and UTF-8 output configuration.

- [ ] **Step 2: Run CLI tests and verify failure**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_search_cli -v`
Expected: FAIL on missing CLI behavior.

- [ ] **Step 3: Implement argument parsing and execution**

Apply filters before ranking, require `--query`, `--interactive`, or `--dry-run`, and reject conflicting one-shot/interactive modes. Dry run prints corpus/filter/limit configuration and exits without reading stdin. Keep output English and use clear result headers.

- [ ] **Step 4: Run tests and real smoke commands**

Run: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Run: `.\.venv\Scripts\python.exe -B scripts/search_cli.py --dry-run`
Run: `.\.venv\Scripts\python.exe -B scripts/search_cli.py --query "coursework deadline" --filter category=study --limit 2 --full`
Run scripted interactive input with `help`, a query, and `quit`.
Expected: exit 0, relevant English chunks, no credential/network access.

### Task 4: Documentation, Secret Hygiene, and Repository Verification

**Files:**
- Modify: `README.md`
- Modify: `.gitignore`
- Modify: `.env.example` only to correct inaccurate English comments
- Modify: `frontend/README.md`
- Modify: `.github/workflows/ci.yml`

- [ ] **Step 1: Update documentation and ignore rules**

Rewrite the root README in accurate English, including actual `/api/v1/search/query` behavior, credential requirements, offline lexical limitations, and CLI examples. Replace the default frontend README with project-specific build instructions. Ignore `.env.*` but explicitly unignore `.env.example`; correct any claim that an unwired mock LLM is automatically selected.

- [ ] **Step 2: Wire CI smoke checks**

Run unit discovery, `scripts/search_cli.py --dry-run`, and a one-shot query in the backend job; retain existing compile, eval, and frontend build checks.

- [ ] **Step 3: Run full verification and secret audit**

Run backend tests/compile/eval/CLI checks and `npm ci && npm run build` in `frontend`. Run `git check-ignore` for `.env` and `campusmind_session.session`, `git ls-files` for secret patterns, `git diff --check`, and status. Do not open secret contents.

- [ ] **Step 4: Commit**

```bash
git add scripts/search_cli.py examples/search_corpus.jsonl tests/test_search_cli.py README.md frontend/README.md .gitignore .env.example .github/workflows/ci.yml
git commit -m "feat: add offline interactive search CLI"
```
