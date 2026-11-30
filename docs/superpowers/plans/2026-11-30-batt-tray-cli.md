# Batt Tray CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add identical privacy-safe JSON, watch, interval, and device-filter CLI behavior to all four batt-tray variants and make their user-facing UI English.

**Architecture:** Keep pure JSON/filter helpers beside the existing device models and argument parsing in small CLI modules. Branch into hardware scan/demo output before tray initialization or single-instance locking; never alter scanner/history/alert behavior for CLI filters.

**Tech Stack:** Rust, C++17, Win32, D-Bus, existing native test runners and GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-30-profile-interactivity-design.md`

## Global Constraints

- Work only in `D:\Projects\win_ms` on `main` (remote `batt-tray`).
- Implement the same flags and JSON fields in `windows/rust`, `windows/cpp`, `linux/rust`, and `linux/cpp`.
- Add no serialization or other third-party dependency.
- JSON contains only `slot`, `name`, `percent`, `online`, and `charging`; never keys, addresses, container IDs, paths, or serials.
- All tray/menu/notification/slot labels and new CLI text are English; behavior remains unchanged.
- Do not change the six-column `devices.tsv` format or tray visibility helpers.

## Review Focus

- Quotes, backslashes, newlines, control characters, and Unicode in device names must produce valid UTF-8 JSON; pin in Tasks 1–2.
- Offline slots must use JSON `percent: null`, not a misleading numeric battery level; pin in Tasks 1–2.
- Empty filters include all slots; unmatched and English slot/name filters have deterministic case-insensitive behavior; pin in Tasks 1–2.
- Watch intervals outside `1..3600`, missing values, and invalid numbers must fail before tray/lock setup; pin in Task 3.
- CLI scans must not fail merely because a tray instance is already running; Task 3 verifies branch ordering and platform prerequisites.

---

### Task 1: Rust JSON and Device Filtering

**Files:**
- Modify: `windows/rust/src/device.rs`
- Modify: `linux/rust/src/device.rs`

**Interfaces:**
- Produces in both modules: `pub fn format_json(states: &[DeviceState; 3], filter: Option<&str>) -> String`.
- Produces in both modules: `pub fn format_text(states: &[DeviceState; 3], filter: Option<&str>) -> String`.
- JSON shape: `{"devices":[{"slot":"mouse","name":"...","percent":87,"online":true,"charging":false}]}` with stable slots `mouse`, `keyboard`, `headphones`.

- [ ] **Step 1: Write failing Rust helper tests**

Add equivalent inline tests to both device modules. Assert exact valid JSON, escaping, Unicode preservation, offline null percent, omission of private fields, empty/all filters, case-insensitive slot and device-name filters, unmatched empty array, and readable text output.

- [ ] **Step 2: Run tests and verify failure**

Run: `cargo test --manifest-path windows/rust/Cargo.toml`
Run: `cargo test --manifest-path linux/rust/Cargo.toml` in an available Linux environment or CI.
Expected: FAIL on missing formatting functions.

- [ ] **Step 3: Implement dependency-free helpers**

Use the existing three slot specifications, manual JSON escaping, and case-insensitive matching against stable slot IDs, English labels, and state display names. Filtering affects only the formatted output and never mutates states.

- [ ] **Step 4: Run Rust helper tests**

Run the same two Cargo test commands. Expected: all existing and new tests PASS.

### Task 2: C++ JSON and Device Filtering

**Files:**
- Modify: `windows/cpp/device.hpp` and `windows/cpp/device.cpp`
- Modify: `linux/cpp/device.hpp` and `linux/cpp/device.cpp`
- Modify: `tests/win_cpp_tests.cpp`
- Modify: `tests/linux_cpp_tests.cpp`

**Interfaces:**
- Windows produces: `std::string FormatJson(const std::array<DeviceState, 3>& states, const std::wstring& filter = L"")` and `std::wstring FormatText(...)`.
- Linux produces the same semantic functions with `std::string` filters/text.
- JSON field names and values exactly match Task 1.

- [ ] **Step 1: Write failing C++ helper tests**

Mirror the Rust JSON/filter cases, including Windows wide-string Unicode/control escaping and Linux UTF-8 handling. Assert private `key`, `containerId`/`bthAddr` data never appears.

- [ ] **Step 2: Compile/run tests and verify failure**

Use the existing `cl` command for `tests/win_cpp_tests.cpp` and existing `g++` command for `tests/linux_cpp_tests.cpp` in Linux/CI. Expected: compilation fails on missing functions.

- [ ] **Step 3: Implement C++ helpers**

Reuse existing text sanitization/case conversion where appropriate. Emit UTF-8 JSON manually, JSON `null` for offline percent, and no hardware identifiers. Keep functions in `device.cpp` so existing CI link commands need no new source.

- [ ] **Step 4: Compile/run C++ tests**

Run both existing test binaries. Expected: all existing and new tests PASS.

### Task 3: Four-Variant CLI Parsing and Snapshot Loops

**Files:**
- Create: `windows/rust/src/cli.rs` and `linux/rust/src/cli.rs`
- Create: `windows/cpp/cli.hpp` and `linux/cpp/cli.hpp`
- Modify: all four `main.rs`/`main.cpp` entry points
- Modify: Windows Rust `vendor_hid.rs` and Windows C++ `vendor_hid.hpp/.cpp` only to reuse console output helpers
- Modify: Linux Rust `scan_worker.rs` only to expose the private system-bus opener internally
- Modify: existing Rust/C++ tests for interval parsing

**Interfaces:**
- Flags: `--json`, `--watch`, `--interval SECONDS`, `--device TEXT`; existing Linux `--demo` composes with them.
- Default watch interval: `5` seconds; accepted range `1..3600`.
- `--json` alone emits one JSON document; `--watch` emits human snapshots; `--json --watch` emits NDJSON and flushes each line.
- `--interval` requires `--watch`; `--device` requires `--json` or `--watch`.

- [ ] **Step 1: Write failing parser tests**

Test defaults, valid bounds `1` and `3600`, rejection of `0`, `3601`, negative, nonnumeric/nonfinite, missing interval/device values, and invalid flag combinations.

- [ ] **Step 2: Run parser tests and verify failure**

Run the native test commands for each host-supported variant. Expected: missing parser failure.

- [ ] **Step 3: Implement parsers and CLI branches**

Parse before mutex/lock/tray setup. Windows initializes COM and reuses `scan_all_devices`/`ScanAllDevices` plus console attachment; Linux opens a private system bus and reuses scanners or existing demo states. Print through the Task 1/2 formatters, sleep only between snapshots, flush every write, and rely on normal Ctrl+C termination.

- [ ] **Step 4: Run hardware-independent smoke checks**

On Windows, run Rust/C++ `--json` and parse stdout as JSON even when no devices are present. On Linux, run `--demo --json`, `--demo --json --device mouse`, and a short scripted `--demo --json --watch --interval 1`; validate every line as JSON and verify filters/interval errors. Use Linux CI where local execution is unavailable.

### Task 4: English UI, README, Builds, and Commit

**Files:**
- Modify: Russian user-facing strings in `windows/rust/src/*`, `windows/cpp/*`, `linux/rust/src/*`, and `linux/cpp/*`
- Modify: `README.md`

- [ ] **Step 1: Translate UI labels without behavior changes**

Change slot names to `Mouse`, `Keyboard`, `Headphones`; translate tray/SNI menus, tooltips, offline/charging states, notifications, history labels, and startup warnings in all four implementations. Do not alter settings keys, protocols, timing, or hot behavior.

- [ ] **Step 2: Rewrite and clarify README**

Keep accurate verified benchmark wording, document platform-specific flags and identical CLI JSON schema, add watch/filter examples, correct Linux `libdbus` and output paths, distinguish battery sources/platform support, and replace the missing-screenshot placeholder with CLI examples.

- [ ] **Step 3: Run the complete available verification matrix**

Run all Rust/C++ tests and release builds locally where supported, then Linux CI equivalents. Run `git diff --check`, inspect JSON with a parser, audit for remaining Russian user-facing strings in touched source, and check secrets/status. Clearly distinguish local from CI-only results.

- [ ] **Step 4: Commit**

```bash
git add windows linux tests README.md
git commit -m "feat: add live battery snapshot CLI"
```
