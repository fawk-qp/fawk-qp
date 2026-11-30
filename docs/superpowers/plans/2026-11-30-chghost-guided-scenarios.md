# ChGhost Guided Scenarios Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an accurate English interactive hotkey guide while preserving every ChGhost Russian UI string and application behavior.

**Architecture:** Documentation-only walkthrough linked from the README, grounded in the v2.4.2-compatible hotkey handlers and current post-v2.4.2 anti-draw behavior. Quote Russian statuses verbatim and explain them in English.

**Tech Stack:** Markdown, .NET 10 WPF, xUnit verification.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Work only in `D:\Projects\ChGhost` on `main`.
- Modify only `README.md` and create `docs/GUIDED_SCENARIOS.md`.
- Do not modify XAML, Russian UI strings, application logic, tests, models, settings, or version metadata.
- Do not add screenshots or disable capture exclusion.
- Commit message and documentation are English; quoted Russian UI messages remain exact.

## Review Focus

- `Alt+M` is protected/forward-only, not a symmetric healthy-ONNX toggle; verify against decision tests in Task 1.
- `Alt+T` changes hint display pacing, not Stockfish movetime; verify wording in Task 1.
- `Alt+3` smart-start/rescan is not `Alt+5` calibration reset; verify the troubleshooting guide in Task 1.
- `Alt+Q` closes without confirmation; `Alt+F4` is an instruction on registration failure, not an automatically registered fallback; verify in Task 1.
- Anti-draw has no documented hotkey and remains independent of advisor/pacing toggles; verify in Task 1.

---

### Task 1: Guided Hotkey and Anti-Draw Scenarios

**Files:**
- Create: `docs/GUIDED_SCENARIOS.md`
- Modify: `README.md`

**Interfaces:**
- Documentation sections: conventions, overlay anatomy, `Alt+3`, `Alt+H`, `Alt+T`, `Alt+M`, `Alt+Q`, anti-draw, troubleshooting, verification checklist.

- [ ] **Step 1: Extract the exact behavior references**

Read the hotkey definitions/handlers and focused tests. Record the exact Russian statuses, arrow colors, persistence behavior, and expected next actions without editing source files.

- [ ] **Step 2: Write the guided scenarios**

For each hotkey provide prerequisites, action, expected Russian status, English explanation, and recovery/next step. Include first-analysis auto-detection, advisor arrow colors, blitz/rapid pacing ranges, ONNX model fallback order, graceful shutdown delay, and anti-draw log evidence.

- [ ] **Step 3: Link the guide and correct README hotkey text**

Add a prominent README link. Replace the inaccurate `ONNX ↔ Template` row with the protected ONNX/forward-switch/session-fallback behavior. Keep all other accurate hotkey documentation intact.

- [ ] **Step 4: Verify documentation against code**

Check every quoted Russian status and hotkey statement against `MainWindow.xaml.cs`, settings defaults, and focused tests. Confirm the guide explicitly covers all five Review Focus items and contains no unsupported screenshot/capture instructions.

### Task 2: Full Verification and Commit

**Files:**
- Verify only: all repository files

- [ ] **Step 1: Prove the diff is documentation-only**

Run: `git diff --name-only`
Expected: exactly `README.md` and `docs/GUIDED_SCENARIOS.md`.

- [ ] **Step 2: Run application tests and build**

Run: `dotnet test -c Release --nologo`
Run: `dotnet build .\ChGhost.sln -c Release --nologo`
Expected: all tests pass and build succeeds; record the actual test count.

- [ ] **Step 3: Run final documentation and secret checks**

Run `git diff --check`, inspect status, and confirm no `.env`, session, settings, log, model-output, or build artifact is staged.

- [ ] **Step 4: Commit**

```bash
git add README.md docs/GUIDED_SCENARIOS.md
git commit -m "docs: add interactive hotkey scenarios"
```
