# Neuro Project Interactivity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an English synthetic EEG sandbox, a reliable quick-check CLI, and a validated live-dashboard screenshot to `Neuro_Project`.

**Architecture:** Generate deterministic four-channel EEG beside the existing spectral analyzer and feed it into the existing Streamlit signal/rhythm views. Keep the 989-feature classifier isolated from synthetic raw channels; use Edge/Playwright only for capturing the running dashboard.

**Tech Stack:** Python, NumPy, pandas, SciPy, Streamlit, FastAPI, XGBoost, Playwright, Microsoft Edge.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Work only in `D:\Projects\Neuro_Project` on `main`.
- All dashboard, report, CLI, README, and commit text is English.
- Synthetic data is four-channel spectral demo data, never classifier input.
- The screenshot must be a valid non-empty PNG rendered from the live Streamlit app.
- Do not casually reinstall or downgrade the working local environment.

## Review Focus

- Invalid duration, sample rate, noise, state, or seed input must produce a clear error rather than NaN/ambiguous output; pin validation in Task 1 tests.
- Short signals and Welch frequency-band edges must not crash; pin a minimum-duration generator/analyzer test in Task 1.
- Synthetic mode must never call `/predict`; pin the branch with a dashboard source check in Task 2 and live capture in Task 4.
- Missing XGBoost/model artifacts must produce an explicit quick-check failure or deliberate `--skip-model` skip; pin in Task 3.
- Headless browser failure must not leave a fake/empty PNG or orphan server; Task 4 validates the image and stops processes.

---

### Task 1: Deterministic Synthetic EEG Generator

**Files:**
- Modify: `analytics.py`
- Create: `tests/test_synthetic.py`

**Interfaces:**
- Produces: `generate_synthetic_eeg(duration_s: float = 4.0, fs: int = 128, state: str = "relax", noise: float = 0.25, seed: int = 42) -> pd.DataFrame`.
- Output columns: `AF3`, `F3`, `FC5`, `T7`, `Label`; labels are `0` relax, `1` concentration, `2` fatigue.

- [ ] **Step 1: Write failing generator tests**

Use `unittest`. Assert deterministic equality for repeated seeds, difference across seeds, exact columns/shape, finite values, expected labels, alpha dominance for relax, beta dominance for concentration, and theta-plus-delta dominance for fatigue. Assert `ValueError` for unknown state, duration outside `2..10`, sample rate outside `64..256`, negative/nonfinite noise, and noninteger seed.

- [ ] **Step 2: Run tests and verify the missing interface fails**

Run: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Expected: FAIL because `generate_synthetic_eeg` does not exist.

- [ ] **Step 3: Implement the generator in `analytics.py`**

Use `np.random.default_rng(seed)`, sinusoidal band components, per-channel phase/amplitude variation, and reproducible noise. Keep amplitudes in plausible microvolt ranges and return finite float channel data plus the numeric label.

- [ ] **Step 4: Run generator tests**

Run: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Expected: all synthetic tests PASS, including the shortest duration at 64 Hz.

### Task 2: English Streamlit Sandbox and Classification Guard

**Files:**
- Modify: `dashboard.py`
- Modify: `analytics.py`
- Test: `tests/test_dashboard_contract.py`

**Interfaces:**
- Consumes: `generate_synthetic_eeg(...)` from Task 1.
- Produces: sidebar source values `CSV dataset` and `Synthetic EEG sandbox`; query parameter `demo=1` selects synthetic mode by default.

- [ ] **Step 1: Write a failing dashboard contract test**

Parse `dashboard.py` with `ast` and inspect source constants. Assert the synthetic source, `demo` query parameter, English classification-disabled explanation, and cached data loader are present; assert the synthetic branch does not call the prediction request.

- [ ] **Step 2: Run the contract test and verify it fails**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_dashboard_contract -v`
Expected: FAIL on missing sandbox contract.

- [ ] **Step 3: Implement the sandbox and English UI**

Add the source selector and state/duration/fs/noise/seed controls. Cache CSV and synthetic loading, reuse signal/rhythm views, close Matplotlib figures, and disable classification in synthetic mode with the 989-feature explanation. Translate all dashboard labels and `EEGInterpreter` clinical reports to English without changing report structure.

- [ ] **Step 4: Run unit and syntax checks**

Run: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Run: `.\.venv\Scripts\python.exe -B -m compileall -q analytics.py api.py dashboard.py neuro_project.py neuro_project_v2.py`
Expected: PASS with no syntax errors.

### Task 3: Quick-Check CLI and Runtime Dependencies

**Files:**
- Create: `quick_check.py`
- Modify: `requirements.txt`
- Modify: `api.py`
- Modify: `.github/workflows/ci.yml`
- Test: `tests/test_quick_check.py`

**Interfaces:**
- Produces: `main(argv: list[str] | None = None) -> int` and CLI flags `--skip-model`, `--dataset`, `--api-url`.

- [ ] **Step 1: Write failing quick-check tests**

Test the check runner’s nonzero exit on a failed check, deliberate model skip, and successful generator/metadata checks with temporary paths or injected runners. Avoid requiring network in unit tests.

- [ ] **Step 2: Run tests and verify failure**

Run: `.\.venv\Scripts\python.exe -B -m unittest tests.test_quick_check -v`
Expected: FAIL because `quick_check.py` is absent.

- [ ] **Step 3: Implement the CLI**

Print ASCII `[PASS]`, `[FAIL]`, and `[SKIP]`. Check generator behavior, 10 Hz alpha response, model metadata count/targets, and AST parsing. By default load the model and verify 989-feature prediction/probability sum; `--dataset` opts into CSV schema checks and `--api-url` opts into a live HTTP check. Replace startup emoji prints in `api.py` with ASCII-safe messages.

- [ ] **Step 4: Declare dependencies and wire CI**

Add compatible `xgboost>=2.0` and `joblib>=1.3`; set a Streamlit floor compatible with `width="stretch"`. Add `quick_check.py` and tests to CI, running the full offline quick check and unit discovery.

- [ ] **Step 5: Run quick check and full local tests**

Run: `.\.venv\Scripts\python.exe -B quick_check.py`
Run: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Expected: exit 0; all checks/tests PASS.

### Task 4: Live Screenshot, English README, and Final Verification

**Files:**
- Create: `docs/screenshots/dashboard.png`
- Modify: `README.md`

- [ ] **Step 1: Rewrite documentation before capture**

Rewrite the root README in technical English with accurate implemented capabilities, setup, sandbox, quick-check, API, test commands, and the image embed `![Synthetic EEG analytics dashboard](docs/screenshots/dashboard.png)`. Remove current-feature claims unsupported by code.

- [ ] **Step 2: Start the dashboard and capture synthetic mode**

Run Streamlit headlessly on `127.0.0.1:8501`, wait for HTTP readiness, then use cached Playwright with `channel="msedge"` at `1440x1000` to open `http://127.0.0.1:8501/?demo=1`, wait for `.kaggle-title` and rendered plots, and capture the exact PNG path. Use direct Edge headless only as fallback.

- [ ] **Step 3: Validate and visually inspect the PNG**

Decode with Pillow, call `verify()`, confirm dimensions and nontrivial byte size/color variance, and inspect the rendered image for English labels, visible charts, and no clipping/blank content. Stop Streamlit and browser processes afterward.

- [ ] **Step 4: Run final repository checks**

Run unit discovery, quick check, compile checks, `git diff --check`, and a secret/untracked-file audit. Confirm the README image path exists.

- [ ] **Step 5: Commit**

```bash
git add analytics.py api.py dashboard.py quick_check.py requirements.txt README.md tests .github/workflows/ci.yml docs/screenshots/dashboard.png
git commit -m "feat: add synthetic EEG sandbox and dashboard checks"
```
