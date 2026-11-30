# Fawk QP Profile Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish the approved design/plans, fix profile visual/text defects, and accurately present the new project interactivity.

**Architecture:** Keep the existing visual system and static SVG structure, making targeted text/layout corrections after project verification. Finish with a coordinated secret, image, branch, and push audit across all six project repositories plus the profile.

**Tech Stack:** Markdown, SVG, PNG/JPEG, Python Pillow/XML tooling, Git, GitHub CLI.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Profile work occurs in `D:\Projects\fawk-qp` on `main`.
- All new documentation, profile copy, SVG labels, and commit messages are English.
- Preserve the existing 880×104 benchmark-card layout and overall profile visual identity.
- Replace `Measured` with `Verified`; do not invent new benchmark measurements.
- Push `main` everywhere except `campusmind`, which pushes `master`.

## Review Focus

- SVG fallback fonts must not recreate overflow; Task 2 checks conservative text widths, not only Segoe UI.
- Hardcoded commit/CI/test claims must not become stale after the feature commits; Task 2 uses stable labels or verified results.
- README relative image paths must resolve on GitHub; Task 2 checks every local embed.
- Secret scans must not print secret contents; Task 3 uses filenames/tracking metadata only.
- A push is incomplete until local and upstream commit IDs match and `git status --short --branch` is clean; Task 3 verifies every repository.

---

### Task 1: Publish Approved Design and Implementation Plans

**Files:**
- Create: `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`
- Create: the six repository plans under `docs/superpowers/plans/`

- [ ] **Step 1: Validate plan/spec coverage**

Confirm separate plans exist for Neuro, CampusMind, financial_exchange, batt-tray, ChGhost, and profile/finalization. Check that every design repository section has implementation and verification tasks.

- [ ] **Step 2: Commit the approved documentation**

```bash
git add docs/superpowers/specs/2026-11-30-profile-interactivity-design.md docs/superpowers/plans
git commit -m "docs: design cross-repository interactivity upgrades"
```

### Task 2: Fix Profile Assets and Project Descriptions

**Files:**
- Modify: `README.md`
- Modify: `assets/project-benchmarks.svg`
- Modify: `assets/repo-telemetry.svg`
- Modify: `assets/footer.svg`
- Modify other telemetry SVGs only when required to replace stale verified claims

- [ ] **Step 1: Apply targeted SVG corrections**

Use `Hybrid C++ (pybind11) MPT core + Tinkoff Invest API &amp; Telegram bot` and `Efficient Frontier · GIL-free native core · Pure-Python fallback` to fix overflow. Change `Measured` to `Verified`, replace `6 commits · MIT` with stable `Interactive CLI · MIT`, rename `Live Repo Audit` to `Repo Snapshot`, and correct `Built cleanly in Python` to `Built with Python`. Keep whitespace collapsed unless every preserved-space line is separately verified.

- [ ] **Step 2: Refresh English project/profile copy**

Document the Neuro synthetic sandbox/quick check, CampusMind offline search CLI, financial portfolio comparison CLI, batt-tray live JSON/watch CLI, and ChGhost guided scenarios. Change `measured WS idle` to `verified idle working set`, improve grammar, and avoid claims not verified after implementation.

- [ ] **Step 3: Validate assets and links**

Parse every SVG as XML, decode every PNG/JPEG with Pillow, verify dimensions/nonzero content, inspect the benchmark card under common fallback-font width assumptions, confirm `Measured` is absent, and check all local README image links. Run `git diff --check`.

- [ ] **Step 4: Commit profile updates**

```bash
git add README.md assets
git commit -m "docs: refresh verified project interactivity"
```

### Task 3: Cross-Repository Release Audit and Push

**Files:**
- Verify all six project repositories and `D:\Projects\fawk-qp`

- [ ] **Step 1: Review final diffs and verification evidence**

For each repository inspect the final diff, test/build results, screenshot/assets, and English documentation. Ensure no environment-limited check is reported as executed successfully.

- [ ] **Step 2: Audit secrets and generated artifacts**

Use `git status --short`, `git ls-files`, `git diff --cached --name-only`, and ignore checks for `.env`, `.env.*` except `.env.example`, `*.session*`, tokens, logs, local settings, and build outputs. Do not print file contents. Confirm CampusMind local `.env` and session remain untracked/ignored.

- [ ] **Step 3: Push each committed branch**

Push `main` for Neuro_Project, financial_exchange (`wna_sip`), batt-tray (`win_ms`), ChGhost, and fawk-qp; push `master` for campusmind. Use the authenticated `fawk-qp` GitHub account.

- [ ] **Step 4: Monitor required CI and resolve regressions**

Check GitHub Actions for repositories with workflows, especially all Linux batt-tray variants. If a pushed regression appears, apply the narrowest tested fix, commit in English, and rerun verification before the final report.

- [ ] **Step 5: Confirm final status**

For every repository run `git status --short --branch` and compare local HEAD with `@{upstream}`. Expected: clean tree, correct upstream, no ahead/behind commits. Report per repository: interactivity added, screenshot/assets, verification, commit, push, and final status.
