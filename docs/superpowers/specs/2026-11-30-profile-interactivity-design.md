# Cross-Repository Interactivity and Profile Upgrade Design

Date: 2026-11-30
Status: Awaiting approval

## Intent

Upgrade the six project repositories and the `fawk-qp` profile with working offline-first interactivity, accurate English documentation, useful visual assets, and verified builds. The result should make every project easy to try locally without credentials, production data, or external services.

## Goals

- Add a deterministic synthetic EEG sandbox and quick-check command to `Neuro_Project`.
- Generate and validate a real `Neuro_Project/docs/screenshots/dashboard.png` and embed it in the README.
- Add offline interactive/search CLI workflows to `campusmind` and `financial_exchange`.
- Add live/watchable, machine-readable battery snapshots and CLI-only device filtering to `batt-tray` without changing tray behavior.
- Add an English guided hotkey walkthrough to `ChGhost` while preserving the Russian application UI and test logic.
- Convert root project READMEs, new feature/interactivity text, commit messages, and profile copy to clear technical English.
- Fix `fawk-qp/assets/project-benchmarks.svg` text overflow and replace `Measured` terminology with `Verified`.
- Run focused and existing verification, audit secret-file handling, commit each repository, and push its tracking branch.

## Non-goals

- No production database migration, Telegram workflow redesign, external API integration, or credentials-dependent test requirement.
- No retraining of the EEG model and no claim that synthetic four-channel EEG is valid classifier input.
- No ChGhost application behavior, Russian UI string, hotkey logic, or test-logic changes.
- No screenshot that requires disabling ChGhost capture exclusion.
- No new runtime dependency for `batt-tray` JSON output.
- No wholesale rewrite of historical articles, archived plans, datasets, or unrelated application localization.

## Constraints

- All root READMEs, new documentation, new UI/CLI labels, commits, and profile text are English. ChGhost's Russian UI remains exactly as in v2.4.2 behavior; its English guide may quote Russian status messages verbatim for troubleshooting.
- Existing local `.env` and `*.session*` files must remain untracked and must never be printed or committed.
- `Neuro_Project` model input is 989 engineered features; the sandbox generates four raw channels and therefore uses spectral visualization only.
- `financial_exchange` C++ and Python optimizers use different algorithms and covariance conventions. Comparison reports metrics and constraints but does not require identical weights.
- `batt-tray` CLI output must run before tray initialization and single-instance locking. It must not emit Bluetooth addresses, container IDs, paths, or serial numbers.
- Existing user work is preserved. All six repositories started clean; any unexpected pre-existing change discovered during implementation is left alone and reported.
- The screenshot must be a valid, non-empty PNG rendered from the running Streamlit application, not a static substitute.

## Approaches Considered

### Selected: offline-first, minimal product changes

Add self-contained generators, demo data, CLI adapters, and pure formatting/filter helpers around existing engines. This provides reproducible demonstrations and focused tests without credentials or service orchestration.

### Rejected: backend-integrated interactivity

Extending the Neuro API, CampusMind database/RAG service, and financial Telegram bot would increase configuration, migration, and test scope. It is unnecessary for the requested local demonstrations.

### Rejected: documentation/static mockups only

This would not provide working simulations or interactive CLIs and would not satisfy the real Neuro dashboard screenshot requirement.

## Repository Designs

### 1. `Neuro_Project` (`D:\Projects\Neuro_Project`, `main`)

**Synthetic sandbox**

- Add a deterministic generator, preferably in `analytics.py` beside the spectral analyzer, using NumPy and pandas only.
- Inputs: mental state (`relax`, `concentration`, `fatigue`), duration, sample rate, noise, and random seed.
- Output: a finite DataFrame with four channels (`AF3`, `F3`, `FC5`, `T7`) and a numeric label.
- Use distinct spectral profiles: alpha-dominant relaxation, beta-dominant concentration, and stronger theta/delta fatigue.
- Add an English sidebar data-source selector and sandbox controls to `dashboard.py`.
- Reuse the existing signal and rhythm visualizations. Cache generated data and close Matplotlib figures after rendering.
- In synthetic mode, replace model classification with an explicit explanation that classification requires 989 engineered features and is disabled for raw synthetic channels.
- Convert the complete user-facing dashboard and clinical-report text in `dashboard.py` and `analytics.py` to English so the committed screenshot and interactive workflow are not bilingual.

**Quick check**

- Add `quick_check.py` with ASCII `[PASS]`/`[FAIL]` output and a nonzero exit on failure.
- Check generator shape/finite values/labels, alpha-band behavior on a known 10 Hz signal, model metadata, and Python syntax.
- Check model loading/prediction by default; support `--skip-model` for lightweight environments and optional live API/dataset checks.
- Add missing model-runtime dependencies (`xgboost` and explicit `joblib`) to `requirements.txt`; avoid unrelated environment downgrades.

**Screenshot and documentation**

- Add a deterministic sandbox URL/state for capture if needed, avoiding the 61 MB CSV during screenshot generation.
- Run Streamlit headlessly and capture the live dashboard using cached Playwright with installed Edge (`channel: msedge`). Fall back to direct Edge headless only if necessary.
- Save `docs/screenshots/dashboard.png`; verify PNG decoding, dimensions, non-trivial file size, and visual content before committing.
- Rewrite the root README in accurate technical English, embed the screenshot, document sandbox/quick-check commands, and remove unsupported real-time/API/LLM claims from current-feature descriptions.

### 2. `campusmind` (`D:\Projects\campusmind`, `master`)

- Add `scripts/search_cli.py` as a standalone offline CLI. It must not import application settings, database sessions, Telegram providers, or LLM providers.
- Reuse the in-memory vector store and deterministic mock embedder where useful. Because hash embeddings are not semantic, add a small deterministic lexical ranking component for meaningful offline demonstration, and label the mode accurately.
- Provide an English bundled demo corpus separate from retrieval evaluation fixtures so existing evaluation metrics do not change.
- Flags:
  - `--query TEXT` for one-shot search; repeatable if straightforward.
  - `--interactive` for a REPL with `help`, `quit`/`exit`, and EOF handling.
  - repeatable `--filter KEY=VALUE` with AND semantics and case-insensitive scalar matching.
  - `--corpus PATH`, `--limit N`, `--min-score`, `--full`, and `--dry-run`.
- Display rank, score, chunk ID, available metadata, and text; `--full` disables truncation. Interactive commands allow changing the limit and showing complete chunks.
- Dry run loads, filters, and indexes the corpus, prints counts/configuration, and exits without reading stdin.
- Add offline tests for filter parsing/matching, corpus loading, ranking/display, query mode, dry-run, empty-filter results, and scripted interactive exit.
- Rewrite the root README in English with accurate routes, credential requirements, CLI examples, and dry-run limitations. Replace the default frontend README with concise project-specific English instructions if touched.
- Keep `.env` and `campusmind_session.session` ignored and untracked. Ensure ignore rules cover `.env.*` while explicitly allowing `.env.example`.

### 3. `financial_exchange` (`D:\Projects\wna_sip`, `main`)

- Restore the expected `cpp_core/portfolio_optimizer.h` filename (currently misnamed `file_manager.h`) so existing includes and documentation agree.
- Extend `bench_optimizer.py`; do not modify the Telegram bot.
- Generate asset specifications once and pass identical returns/prices to Python and C++ backends.
- Add search paths for `cpp_core/build` and `cpp_core/build/Release` when importing `portfolio_core`.
- Normalize Python dictionaries and C++ result objects into one result shape with built-in numeric values.
- Support Sharpe, target-return, and target-volatility modes; configurable risk-free rate, maximum weight, asset count, observations, seed, and iterations.
- Add `--compare` for Python versus `portfolio_core`, and `--interactive` for prompted parameter/mode selection with sensible defaults.
- Validate finite rates/targets, positive maximum weight, nonnegative target volatility, and feasibility (`asset_count * max_weight >= 1`). Report unavailable C++ as a skip rather than fabricating a result.
- Comparison output includes backend, elapsed time, expected return, volatility, Sharpe ratio, weight sum, maximum weight, and target error where applicable. Document stochastic C++ results and algorithm/covariance differences.
- Add offline unit tests for normalization, validation, backend selection/fallback, and deterministic CLI smoke cases. Ensure CI exercises the real SciPy optimizer rather than silently accepting equal-weight fallback.
- Rewrite the root README in English with accurate bot commands, backend capabilities, C++ build instructions, and interactive CLI examples. No screenshot is required for this CLI-only repository.

### 4. `batt-tray` (`D:\Projects\win_ms`, `main`)

- Add the same CLI surface, flag semantics, and JSON field names to all four variants (Windows/Linux, Rust/C++), preserving existing tray defaults:
  - `--json`: emit one privacy-safe JSON snapshot and exit.
  - `--watch`: emit repeated human-readable snapshots until interrupted.
  - `--interval SECONDS`: bounded watch interval with a documented default.
  - `--device TEXT`: case-insensitive name/slot filter applied only to CLI output.
- `--json --watch` emits one JSON object per line and flushes after every snapshot. Existing Linux `--demo` remains available for deterministic demonstrations.
- Branch into CLI mode before mutex/lock/tray setup. Initialize COM for Windows scans and a private system D-Bus connection for Linux scans.
- Implement JSON escaping/formatting without adding dependencies. Include only slot, display name, percentage, charging/connection state, and device entries needed by the filter/output contract.
- Keep filtering out of scanning, history, alerts, and tray visibility. Do not change the six-column `devices.tsv` parser.
- Convert all user-facing tray/menu/notification and slot labels in the four implementations to English without altering behavior. Device filtering must match the English slot names after translation. ChGhost is the only repository whose Russian UI is explicitly preserved; unrelated interfaces such as the financial Telegram bot are outside the localization scope.
- Add pure tests for JSON validity/escaping, privacy fields, device filtering, and interval validation. Run existing Rust/C++ tests and available builds.
- Clean up and clarify the English README, including platform-specific flags, Linux `libdbus`, correct output paths, battery sources, CLI examples, and verified benchmark wording.
- Replace the missing-screenshot placeholder with a CLI usage/example section. Do not add fabricated tray images.

### 5. `ChGhost` (`D:\Projects\ChGhost`, `main`)

- Documentation only: add `docs/GUIDED_SCENARIOS.md` and link it from the README.
- Provide guided scenarios for first analysis (`Alt+3`), advisor mode (`Alt+H`), hint pacing (`Alt+T`), recognizer behavior (`Alt+M`), graceful exit (`Alt+Q`), and anti-draw awareness.
- Include expected Russian status messages, next actions, arrow colors, persistence behavior, and a troubleshooting table.
- Correct the English README description of `Alt+M`: Template to ONNX is available; healthy ONNX is protected; fallback to Template occurs when ONNX is unavailable and is session-only.
- Explain that `Alt+T` controls display pacing rather than Stockfish search time, and anti-draw is not toggled by the documented hotkeys.
- Do not change XAML, Russian UI strings, application logic, tests, models, or version metadata.
- Do not add screenshots because the overlay intentionally excludes itself from capture.

### 6. `fawk-qp` profile (`D:\Projects\fawk-qp`, `main`)

- Commit this design document.
- Shorten the two overflowing lines in `assets/project-benchmarks.svg`; preserve the existing 880×104 layout and verify text stays inside both cards under common font fallbacks.
- Change the badge `Measured` to `Verified` and change README prose to `verified idle working set`.
- Improve English wording and update project rows with the new interactive sandbox/CLI/watch capabilities.
- Avoid stale hardcoded claims where a stable label is better (for example, replace a commit-count badge with a stable project/license label). Keep verified benchmark values unless verification shows they changed.
- Rename misleading static labels such as `Live Repo Audit` to `Repo Snapshot` where touched.
- Validate every SVG as XML and every PNG/JPEG as a decodable image; inspect the benchmark card after editing.

## Implementation Order

1. Commit the approved design in `fawk-qp`.
2. Implement independent repository workstreams in parallel where safe; each workstream owns only its repository.
3. Review all diffs and run focused tests per repository.
4. Generate and inspect the Neuro screenshot after its sandbox is stable.
5. Update the profile after project feature text and verification results are known.
6. Run final test/build matrix, image validation, `git diff --check`, and secret/tracking audits.
7. Commit with concise English Conventional Commit messages and push `main` for all repositories except `campusmind`, which pushes `master`.
8. Confirm every branch is clean and synchronized with its upstream; report any environment-limited check explicitly.

## Verification Matrix

- `Neuro_Project`: quick check, compile/import checks, sandbox behavior, screenshot decode/visual inspection, and existing CI-equivalent checks.
- `campusmind`: new offline CLI tests, retrieval evaluation, compile checks, CLI query/dry-run/interactive scripted smoke tests, and frontend production build.
- `financial_exchange`: new/existing unit tests, Python benchmark modes, comparison smoke test with C++ when build tools are available, and CI-equivalent compile/test commands.
- `batt-tray`: Rust tests for both platforms, C++ tests/builds supported by the host, JSON parse checks using demo/synthetic states, and CLI smoke checks where hardware-independent. Run Linux-specific C++/Rust builds and smoke tests in GitHub Actions or an available Linux environment when the Windows host cannot provide `libdbus`; do not claim local execution for those checks.
- `ChGhost`: full `dotnet test -c Release`, release build, and a diff audit proving Russian UI/application logic were not changed.
- `fawk-qp`: XML/image validation, overflow inspection, link/path checks, and `git diff --check`.

## Completion Criteria

- Every requested interactive workflow has a documented command and a successful offline smoke test.
- The Neuro screenshot exists at the exact requested path, is valid and non-empty, and is linked from the README.
- All root READMEs and new feature/interactivity documentation are English; ChGhost Russian UI and logic are unchanged.
- No secret or session file is staged or committed.
- Tests/builds either pass or any environment-only limitation is clearly identified without claiming success.
- Each repository has an English commit pushed to its requested upstream branch and finishes with a clean, synchronized working tree.
