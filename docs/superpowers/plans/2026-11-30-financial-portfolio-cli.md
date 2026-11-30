# Financial Exchange Portfolio CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add interactive Sharpe/target portfolio selection and honest Python-versus-C++ comparison to `bench_optimizer.py`.

**Architecture:** Generate immutable asset specifications once, construct either backend from those same inputs, and normalize both result types into one reporting shape. Keep Telegram and market-data workflows unchanged.

**Tech Stack:** Python, NumPy, SciPy, C++17, pybind11, CMake, unittest.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Work only in `D:\Projects\wna_sip` on `main` (remote `financial_exchange`).
- Root README, CLI, tests, and commits are English; do not rewrite the Telegram bot localization.
- No network, market credentials, or Telegram token is needed.
- C++ absence is an explicit skip, never a fabricated comparison.
- Do not require equal weights or identical metrics across SLSQP and stochastic simulated annealing.

## Review Focus

- Nonfinite rates/targets and infeasible maximum weights must fail before optimization; pin in Task 1.
- Duplicate/unknown ticker selection and too-short/equal-length return requirements must produce clear errors; pin in Task 1.
- Failed optimizer dictionaries/objects must not be formatted as successful portfolios; pin in Task 2.
- Missing SciPy must be reported rather than silently presented as an SLSQP benchmark; pin in Task 3.
- Stochastic C++ output needs finite/metric checks rather than exact equality; pin comparison smoke tests in Task 3.

---

### Task 1: Asset Specifications and Parameter Validation

**Files:**
- Modify: `bench_optimizer.py`
- Create: `tests/test_bench_optimizer.py`

**Interfaces:**
- Produces: immutable `AssetSpec(ticker: str, name: str, returns: list[float], price: float)`.
- Produces: `build_asset_specs(n_assets: int, n_returns: int, seed: int = 42) -> list[AssetSpec]`.
- Produces: `validate_parameters(assets: int, returns: int, iters: int, risk_free: float, max_weight: float, mode: str, target_return: float | None, target_volatility: float | None) -> None`.
- Produces: `select_specs(specs: list[AssetSpec], tickers: list[str] | None, max_weight: float) -> list[AssetSpec]`.

- [ ] **Step 1: Write failing generation/validation tests**

Assert deterministic generation, unique tickers beyond the base list, exact lengths, finite values, unknown/duplicate ticker rejection, selection order, and errors for nonpositive counts/iterations, nonfinite risk-free/targets, target volatility below zero, max weight outside `0..1`, infeasible full/selected portfolios, missing target for target modes, and irrelevant supplied targets.

- [ ] **Step 2: Run tests and verify failure**

Run: `.\venv\Scripts\python.exe -B -m unittest tests.test_bench_optimizer -v`
Expected: FAIL on missing interfaces.

- [ ] **Step 3: Implement specifications and validation**

Retain the current synthetic normal-return generator and base ticker list. Centralize validation in the listed pure functions and use `argparse.ArgumentTypeError` or `ValueError` messages suitable for CLI display.

- [ ] **Step 4: Run validation tests**

Run: `.\venv\Scripts\python.exe -B -m unittest tests.test_bench_optimizer -v`
Expected: all Task 1 tests PASS.

### Task 2: Backend Construction and Result Normalization

**Files:**
- Modify: `bench_optimizer.py`
- Modify: `tests/test_bench_optimizer.py`

**Interfaces:**
- Produces: `load_cpp_module() -> ModuleType | None`, searching `cpp_core/build` and `cpp_core/build/Release`.
- Produces: `make_optimizer(specs, backend: str, risk_free_rate: float, max_allocation: float)` for `python` or `cpp`.
- Produces: `normalize_result(result: Mapping[str, Any] | object) -> dict[str, Any]`.
- Produces: `run_case(optimizer, mode: str, target_return: float | None, target_volatility: float | None) -> dict[str, Any]`.

- [ ] **Step 1: Write failing adapter tests**

Use fake Python mappings and fake C++ objects with `.optimal_portfolio` and `.weights`. Assert normalized floats, weights, success/error propagation, target dispatch, and identical `AssetSpec` values passed to both fake backends.

- [ ] **Step 2: Run adapter tests and verify failure**

Run: `.\venv\Scripts\python.exe -B -m unittest tests.test_bench_optimizer -v`
Expected: FAIL on missing backend adapters.

- [ ] **Step 3: Implement adapters**

Support only the shared API: constructor risk-free/max allocation, `add_asset`, `optimize_portfolio`, `optimize_for_target_return`, `optimize_for_target_volatility`, and `set_max_allocation` where needed. Normalize NumPy scalars to built-in floats and preserve failures explicitly.

- [ ] **Step 4: Run adapter tests**

Run: `.\venv\Scripts\python.exe -B -m unittest tests.test_bench_optimizer -v`
Expected: all adapter tests PASS.

### Task 3: Benchmark, Comparison, and Interactive CLI

**Files:**
- Modify: `bench_optimizer.py`
- Modify: `tests/test_bench_optimizer.py`
- Modify: `requirements.txt`
- Modify: `.github/workflows/ci.yml`

**Interfaces:**
- Produces: `main(argv: list[str] | None = None) -> int`.
- Flags: `--assets`, `--returns`, `--iters`, `--seed`, `--tickers`, `--risk-free`, `--max-weight`, `--mode {sharpe,return,volatility}`, `--target-return`, `--target-vol`, `--compare`, `--interactive`.

- [ ] **Step 1: Write failing CLI/report tests**

Cover deterministic Sharpe smoke output, target modes, Python-only timing, unavailable C++ skip with exit 0, comparison table fields, invalid argument exit `2`, and scripted interactive prompts using defaults plus one target mode. Patch optimization in unit tests to avoid slow stochastic loops.

- [ ] **Step 2: Run CLI tests and verify failure**

Run: `.\venv\Scripts\python.exe -B -m unittest tests.test_bench_optimizer -v`
Expected: FAIL on missing CLI behavior.

- [ ] **Step 3: Implement CLI and reports**

Interactive prompts cover comma-separated tickers, risk-free rate, max weight, mode, relevant target, iterations, and C++ comparison. Print backend, mean/p95 elapsed milliseconds, return, volatility, Sharpe, weight sum, max weight, and applicable target error. Explain C++ stochastic/covariance differences in output/README rather than hiding them.

- [ ] **Step 4: Fix dependency/CI accuracy**

Add SciPy to runtime requirements and CI installation so the Python benchmark uses SLSQP. Add unit discovery and offline Sharpe/target/comparison smoke commands; missing C++ remains a reported skip.

- [ ] **Step 5: Run real offline CLI checks**

Run: `.\venv\Scripts\python.exe -B -m unittest discover -s tests -v`
Run: `.\venv\Scripts\python.exe -B bench_optimizer.py --assets 5 --iters 3 --returns 100 --compare`
Run target-return and target-volatility smoke commands with feasible max weights.
Expected: exit 0, successful Python optimization, explicit C++ result or skip.

### Task 4: Restore C++ Build and English Documentation

**Files:**
- Rename: `cpp_core/file_manager.h` to `cpp_core/portfolio_optimizer.h`
- Modify: `README.md`

- [ ] **Step 1: Restore the header and build the native module**

Use `git mv` for the header rename, then run `build_cpp.bat` or explicit CMake commands with the working `venv`. Do not edit unrelated optimizer algorithms.

- [ ] **Step 2: Run a real backend comparison when the build succeeds**

Run: `.\venv\Scripts\python.exe -B bench_optimizer.py --assets 5 --iters 3 --returns 100 --compare`
Expected: both backends produce finite valid reports; if host tooling is unavailable, record the exact environment limitation and leave CI/local Python checks green.

- [ ] **Step 3: Rewrite README and verify repository**

Document accurate bot commands, backend differences, native build, all CLI modes/examples, and testing in English. Run existing `test_new_functions` and `test_system.py`, new tests, compile checks, `git diff --check`, and secret/status audits.

- [ ] **Step 4: Commit**

```bash
git add bench_optimizer.py portfolio_optimizer.py requirements.txt README.md tests .github/workflows/ci.yml cpp_core/portfolio_optimizer.h cpp_core/file_manager.h
git commit -m "feat: add interactive portfolio comparison CLI"
```
