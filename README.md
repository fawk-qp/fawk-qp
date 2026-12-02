<p align="center">
  <img src="./assets/banner-echidna.png" alt="Radim — fawk-qp hero banner" width="100%" />
</p>

<p align="center">
  <strong>Radim</strong> · AI Engineering · Backend Architecture · Systems &amp; Security<br/>
  ITMO University (SE &amp; CS), Saint Petersburg · Building local LLM retrieval services, async backends, security labs, and zero-bloat native utilities.
</p>

<p align="center">
  <a href="https://github.com/fawk-qp"><img src="https://img.shields.io/badge/GitHub-%40fawk--qp-242933?style=flat-square&labelColor=0D1117&logo=github&logoColor=F2F4F8" alt="GitHub @fawk-qp" /></a>
  &nbsp;
  <a href="https://t.me/fawkqp"><img src="https://img.shields.io/badge/Telegram-%40fawkqp-242933?style=flat-square&labelColor=0D1117&logo=telegram&logoColor=F2F4F8" alt="Telegram @fawkqp" /></a>
</p>

<p align="center">
  <img src="./assets/divider.svg" alt="" width="100%" />
</p>

## Telemetry & Contribution Activity

<table align="center" width="100%">
  <tr>
    <td width="50%" align="center">
      <img src="./assets/repo-telemetry.svg" alt="Repository Commit Telemetry" width="100%" />
    </td>
    <td width="50%" align="center">
      <img src="./assets/lang-streak.svg" alt="Language Mix and Contribution Streak" width="100%" />
    </td>
  </tr>
</table>

<p align="center">
  <img src="./assets/activity-graph.svg" alt="Contribution Pulse and Activity Heatmap" width="100%" />
</p>

<p align="center">
  <img src="./assets/banner-sakura-tree.svg" alt="Obsidian sumi-e blooming white cherry blossom interlude" width="100%" />
</p>

## Selected Engineering Work

<p align="center">
  <a href="https://github.com/fawk-qp/batt-tray"><img src="./assets/card-batt-tray.svg" alt="batt-tray repository card" width="49%" /></a>
  <a href="https://github.com/fawk-qp/ChGhost"><img src="./assets/card-chghost.svg" alt="ChGhost repository card" width="49%" /></a>
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/campusmind"><img src="./assets/card-campusmind.svg" alt="campusmind repository card" width="49%" /></a>
  <a href="https://github.com/fawk-qp/Neuro_Project"><img src="./assets/card-neuro.svg" alt="Neuro_Project repository card" width="49%" /></a>
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/financial_exchange"><img src="./assets/card-financial.svg" alt="financial_exchange repository card" width="49%" /></a>
  <img src="./assets/card-benchmarks.svg" alt="Verified Runtime and Build Benchmarks" width="49%" />
</p>

| Project | Stack | Focus, Verification &amp; Architecture |
| :--- | :--- | :--- |
| [**batt-tray**](https://github.com/fawk-qp/batt-tray) `v1.4.0` | `Rust` · `C++17` · `Win32` · `libdbus` · `HID / BLE` | Native Windows &amp; Linux tray battery monitor plus `--json` / `--watch` / `--device` CLI (`4.23 MB` verified idle working set, `273 KB` Rust binary, `17/17` Windows Rust + `2/2` Linux Rust + C++ tests, `SHA256SUMS` + attested builds, Windows &amp; Linux CI green). |
| [**ChGhost**](https://github.com/fawk-qp/ChGhost) `v2.4.2` | `C#` · `.NET 10 WPF` · `ONNX Runtime` · `Stockfish UCI` | Desktop chess overlay trainer with dual ONNX vision (`pieces_64x64_universal.onnx` + `48x48` fallback), `PerMonitorV2` click-through overlay, repetition-aware blitz anti-draw, English hotkey reference &amp; usage scenarios (Russian UI preserved), and **377/377 xUnit tests** passing (`2s`, `.NET 10`). |
| [**campusmind**](https://github.com/fawk-qp/campusmind) `tg-study-rag` | `FastAPI` · `PostgreSQL` · `SQLAlchemy` · `asyncpg` · `Alembic` · `Telethon` · `React / Vite` | Async Telegram study-chat ingestion (`Telethon`), Postgres storage, RAG search with modular LLM/embedding providers, and standalone offline `scripts/search_cli.py` + English demo corpus (**58 pytest + React/Vite CI green**). |
| [**Neuro_Project**](https://github.com/fawk-qp/Neuro_Project) | `Python` · `XGBoost` · `SciPy` · `FastAPI` · `Streamlit` · `Docker Compose` | EEG mental-state pipeline (`XGBoost` `98.06%` CV in `models/model_meta.json`), Welch spectral rhythm analysis, deterministic `?demo=1` synthetic EEG sandbox, offline `quick_check.py`, and containerized FastAPI + Streamlit (**45/45 tests, CI green**). |
| [**financial_exchange**](https://github.com/fawk-qp/financial_exchange) | `C++17 (pybind11)` · `Python` · `SciPy` · `Tinkoff Invest API` · `Telegram Bot` | Hybrid C++/Python Markowitz MPT &amp; Efficient Frontier comparator (`bench_optimizer.py` interactive Python SLSQP vs native `portfolio_core` engine) wired to Tinkoff Invest APIs and Telegram bot (**30 pytest + Ubuntu native C++ CI green**). |

<p align="center">
  <img src="./assets/divider.svg" alt="" width="100%" />
</p>

## Tech Stack & Core Architecture

<table>
  <tr>
    <td><strong>Languages</strong></td>
    <td><img src="https://img.shields.io/badge/-Python-0B0E14?style=flat-square&labelColor=D0D7DE&logo=python&logoColor=0B0E14" alt="Python" /> <img src="https://img.shields.io/badge/-C%23-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIj48cGF0aCBkPSJNMTIgMkwyMC41IDdWMTdMMTIgMjJMMy41IDE3VjdMMTIgMloiLz48cGF0aCBkPSJNMTAuNSA5LjJBMy4yIDMuMiAwIDEgMCAxMC41IDE0LjgiLz48cGF0aCBkPSJNMTQuNSA5LjVWMTQuNU0xNy4yIDkuNVYxNC41TTEzLjMgMTFIMTguNE0xMy4zIDEzSDE4LjQiLz48L3N2Zz4%3D" alt="C#" /> <img src="https://img.shields.io/badge/-Rust-0B0E14?style=flat-square&labelColor=D0D7DE&logo=rust&logoColor=0B0E14" alt="Rust" /> <img src="https://img.shields.io/badge/-C%2B%2B-0B0E14?style=flat-square&labelColor=D0D7DE&logo=cplusplus&logoColor=0B0E14" alt="C++" /> <img src="https://img.shields.io/badge/-SQL-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48ZWxsaXBzZSBjeD0iMTIiIGN5PSI1LjUiIHJ4PSI3IiByeT0iMi44Ii8%2BPHBhdGggZD0iTTUgNS41djZjMCAxLjYgMy4xIDIuOCA3IDIuOHM3LTEuMiA3LTIuOHYtNiIvPjxwYXRoIGQ9Ik01IDExLjV2NmMwIDEuNiAzLjEgMi44IDcgMi44czctMS4yIDctMi44di02Ii8%2BPC9zdmc%2B" alt="SQL" /> <img src="https://img.shields.io/badge/-JavaScript-0B0E14?style=flat-square&labelColor=D0D7DE&logo=javascript&logoColor=0B0E14" alt="JavaScript" /> <img src="https://img.shields.io/badge/-TypeScript-0B0E14?style=flat-square&labelColor=D0D7DE&logo=typescript&logoColor=0B0E14" alt="TypeScript" /></td>
  </tr>
  <tr>
    <td><strong>Backend &amp; Data</strong></td>
    <td><img src="https://img.shields.io/badge/-FastAPI-0B0E14?style=flat-square&labelColor=B4BCC8&logo=fastapi&logoColor=0B0E14" alt="FastAPI" /> <img src="https://img.shields.io/badge/-PostgreSQL-0B0E14?style=flat-square&labelColor=B4BCC8&logo=postgresql&logoColor=0B0E14" alt="PostgreSQL" /> <img src="https://img.shields.io/badge/-SQLAlchemy-0B0E14?style=flat-square&labelColor=B4BCC8&logo=sqlalchemy&logoColor=0B0E14" alt="SQLAlchemy" /> <img src="https://img.shields.io/badge/-asyncpg-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48ZWxsaXBzZSBjeD0iMTIiIGN5PSI1LjUiIHJ4PSI3IiByeT0iMi44Ii8%2BPHBhdGggZD0iTTUgNS41djUuNWMwIDEuNSAzLjEgMi44IDcgMi44Ii8%2BPHBhdGggZD0iTTE5IDUuNXY0Ii8%2BPHBhdGggZD0iTTE1LjUgMTEuNUwxMi41IDE2LjVIMTZMMTMuNSAyMS41TDE5IDE1LjJIMTUuM1oiIGZpbGw9IiMwQjBFMTQiIHN0cm9rZT0ibm9uZSIvPjwvc3ZnPg%3D%3D" alt="asyncpg" /> <img src="https://img.shields.io/badge/-Alembic-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTkgM2g2TTEwIDN2NS44TDUgMThhMiAyIDAgMCAwIDEuNyAzaDEwLjZBMiAyIDAgMCAwIDE5IDE4bC01LTkuMlYzIi8%2BPHBhdGggZD0iTTcuNSAxNS41aDkiLz48L3N2Zz4%3D" alt="Alembic" /> <img src="https://img.shields.io/badge/-SQLite-0B0E14?style=flat-square&labelColor=B4BCC8&logo=sqlite&logoColor=0B0E14" alt="SQLite" /> <img src="https://img.shields.io/badge/-Telethon-0B0E14?style=flat-square&labelColor=B4BCC8&logo=telegram&logoColor=0B0E14" alt="Telethon" /></td>
  </tr>
  <tr>
    <td><strong>AI / ML / Inference</strong></td>
    <td><img src="https://img.shields.io/badge/-PyTorch-0B0E14?style=flat-square&labelColor=D0D7DE&logo=pytorch&logoColor=0B0E14" alt="PyTorch" /> <img src="https://img.shields.io/badge/-ONNX%20Runtime-0B0E14?style=flat-square&labelColor=D0D7DE&logo=onnx&logoColor=0B0E14" alt="ONNX Runtime" /> <img src="https://img.shields.io/badge/-llama--server%20%2F%20LM%20Studio-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHJlY3QgeD0iNiIgeT0iNiIgd2lkdGg9IjEyIiBoZWlnaHQ9IjEyIiByeD0iMi41Ii8%2BPHBhdGggZD0iTTkgMnY0TTE1IDJ2NE05IDE4djRNMTUgMTh2NE0yIDloNE0yIDE1aDRNMTggOWg0TTE4IDE1aDQiLz48cGF0aCBkPSJNMTIgOWwxIDIgMiAxLTIgMS0xIDItMS0yLTItMSAyLTF6IiBmaWxsPSIjMEIwRTE0IiBzdHJva2U9Im5vbmUiLz48L3N2Zz4%3D" alt="llama-server / LM Studio" /> <img src="https://img.shields.io/badge/-XGBoost%20%2F%20SciPy-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMiAxMmgzLjVsMi02IDMgMTIgMy0xMCAyLjIgNi41IDIuMy0yLjVIMjIiLz48L3N2Zz4%3D" alt="XGBoost / SciPy" /></td>
  </tr>
  <tr>
    <td><strong>Systems &amp; Desktop</strong></td>
    <td><img src="https://img.shields.io/badge/-.NET%2010%20WPF-0B0E14?style=flat-square&labelColor=B4BCC8&logo=dotnet&logoColor=0B0E14" alt=".NET 10 WPF" /> <img src="https://img.shields.io/badge/-Win32%20API-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0iIzBCMEUxNCI%2BPHBhdGggZD0iTTIgMy44TDEwLjggMi41VjExLjJIMlYzLjhaTTEyIDIuM0wyMiAwLjhWMTEuMkgxMlYyLjNaTTIgMTIuNEgxMC44VjIxLjFMMiAxOS44VjEyLjRaTTEyIDEyLjRIMjJWMjIuOEwxMiAyMS4zVjEyLjRaIi8%2BPC9zdmc%2B" alt="Win32 API" /> <img src="https://img.shields.io/badge/-Bluetooth-0B0E14?style=flat-square&labelColor=B4BCC8&logo=bluetooth&logoColor=0B0E14" alt="Bluetooth" /> <img src="https://img.shields.io/badge/-Qt-0B0E14?style=flat-square&labelColor=B4BCC8&logo=qt&logoColor=0B0E14" alt="Qt" /></td>
  </tr>
  <tr>
    <td><strong>Frontend &amp; Supporting</strong></td>
    <td><img src="https://img.shields.io/badge/-Vue.js-0B0E14?style=flat-square&labelColor=8B949E&logo=vuedotjs&logoColor=0B0E14" alt="Vue.js" /> <img src="https://img.shields.io/badge/-React-0B0E14?style=flat-square&labelColor=8B949E&logo=react&logoColor=0B0E14" alt="React" /> <img src="https://img.shields.io/badge/-Vite-0B0E14?style=flat-square&labelColor=8B949E&logo=vite&logoColor=0B0E14" alt="Vite" /> <img src="https://img.shields.io/badge/-HTML5-0B0E14?style=flat-square&labelColor=8B949E&logo=html5&logoColor=0B0E14" alt="HTML5" /> <img src="https://img.shields.io/badge/-CSS3-0B0E14?style=flat-square&labelColor=8B949E&logo=css&logoColor=0B0E14" alt="CSS3" /> <img src="https://img.shields.io/badge/-Flask-0B0E14?style=flat-square&labelColor=8B949E&logo=flask&logoColor=0B0E14" alt="Flask" /> <img src="https://img.shields.io/badge/-Streamlit-0B0E14?style=flat-square&labelColor=8B949E&logo=streamlit&logoColor=0B0E14" alt="Streamlit" /> <img src="https://img.shields.io/badge/-Pillow-0B0E14?style=flat-square&labelColor=8B949E&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cmVjdCB4PSIzIiB5PSI0IiB3aWR0aD0iMTgiIGhlaWdodD0iMTYiIHJ4PSIyLjUiLz48Y2lyY2xlIGN4PSI4LjUiIGN5PSI5LjUiIHI9IjEuNSIgZmlsbD0iIzBCMEUxNCIgc3Ryb2tlPSJub25lIi8%2BPHBhdGggZD0iTTIxIDE1LjVsLTQuOC00LjgtNi4yIDYuMy0yLjUtMi4zTDMgMTkiLz48L3N2Zz4%3D" alt="Pillow" /> <img src="https://img.shields.io/badge/-Tinkoff%20Invest%20API-0B0E14?style=flat-square&labelColor=8B949E&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0iIzBCMEUxNCI%2BPHJlY3QgeD0iNCIgeT0iOCIgd2lkdGg9IjMuNSIgaGVpZ2h0PSI4IiByeD0iMC44Ii8%2BPHJlY3QgeD0iNS4yIiB5PSIzLjUiIHdpZHRoPSIxLjEiIGhlaWdodD0iMTciLz48cmVjdCB4PSIxMC4yIiB5PSI1IiB3aWR0aD0iMy42IiBoZWlnaHQ9IjEwIiByeD0iMC44Ii8%2BPHJlY3QgeD0iMTEuNCIgeT0iMiIgd2lkdGg9IjEuMiIgaGVpZ2h0PSIxOC41Ii8%2BPHJlY3QgeD0iMTYuNSIgeT0iMTAiIHdpZHRoPSIzLjUiIGhlaWdodD0iNyIgcng9IjAuOCIvPjxyZWN0IHg9IjE3LjciIHk9IjUuNSIgd2lkdGg9IjEuMSIgaGVpZ2h0PSIxNSIvPjwvc3ZnPg%3D%3D" alt="Tinkoff Invest API" /></td>
  </tr>
  <tr>
    <td><strong>Infra &amp; Tools</strong></td>
    <td><img src="https://img.shields.io/badge/-Docker-0B0E14?style=flat-square&labelColor=8B949E&logo=docker&logoColor=0B0E14" alt="Docker" /> <img src="https://img.shields.io/badge/-Git-0B0E14?style=flat-square&labelColor=8B949E&logo=git&logoColor=0B0E14" alt="Git" /> <img src="https://img.shields.io/badge/-GitHub%20Actions-0B0E14?style=flat-square&labelColor=8B949E&logo=githubactions&logoColor=0B0E14" alt="GitHub Actions" /> <img src="https://img.shields.io/badge/-Linux-0B0E14?style=flat-square&labelColor=8B949E&logo=linux&logoColor=0B0E14" alt="Linux" /> <img src="https://img.shields.io/badge/-VMware-0B0E14?style=flat-square&labelColor=8B949E&logo=vmware&logoColor=0B0E14" alt="VMware" /></td>
  </tr>
</table>

### Security & AI Red Teaming

<table>
  <tr>
    <td><strong>AI Security &amp; Red Teaming</strong></td>
    <td><img src="https://img.shields.io/badge/-Garak-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSI3Ii8%2BPGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMi4yIiBmaWxsPSIjMEIwRTE0IiBzdHJva2U9Im5vbmUiLz48cGF0aCBkPSJNMTIgMnYzTTEyIDE5djNNMiAxMmgzTTE5IDEyaDMiLz48L3N2Zz4%3D" alt="Garak" /> <img src="https://img.shields.io/badge/-Promptfoo-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTEyIDJsNyAzdjZjMCA1LTMgOS03IDExLTQtMi03LTYtNy0xMVY1bDctM3oiLz48cGF0aCBkPSJNOS41IDExLjVsMS44IDEuOEwxNSA5LjUiLz48L3N2Zz4%3D" alt="Promptfoo" /></td>
  </tr>
  <tr>
    <td><strong>Pentest &amp; Network Recon</strong></td>
    <td><img src="https://img.shields.io/badge/-Parrot%20OS-0B0E14?style=flat-square&labelColor=B4BCC8&logo=parrotsecurity&logoColor=0B0E14" alt="Parrot OS" /> <img src="https://img.shields.io/badge/-Nmap-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCI%2BPGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iOSIvPjxjaXJjbGUgY3g9IjEyIiBjeT0iMTIiIHI9IjQuNSIvPjxwYXRoIGQ9Ik0xMiAxMkwxOC41IDUuNSIvPjxjaXJjbGUgY3g9IjEyIiBjeT0iMTIiIHI9IjEuNSIgZmlsbD0iIzBCMEUxNCIgc3Ryb2tlPSJub25lIi8%2BPC9zdmc%2B" alt="Nmap" /> <img src="https://img.shields.io/badge/-BloodHound-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiPjxjaXJjbGUgY3g9IjUiIGN5PSI2IiByPSIyLjUiIGZpbGw9IiMwQjBFMTQiIHN0cm9rZT0ibm9uZSIvPjxjaXJjbGUgY3g9IjE5IiBjeT0iNiIgcj0iMi41IiBmaWxsPSIjMEIwRTE0IiBzdHJva2U9Im5vbmUiLz48Y2lyY2xlIGN4PSIxMiIgY3k9IjE4LjUiIHI9IjIuOCIgZmlsbD0iIzBCMEUxNCIgc3Ryb2tlPSJub25lIi8%2BPHBhdGggZD0iTTcuMiA3LjRMMTAuOCAxNk0xNi44IDcuNEwxMy4yIDE2TTcuNSA2aDkiLz48L3N2Zz4%3D" alt="BloodHound" /> <img src="https://img.shields.io/badge/-NetExec-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cmVjdCB4PSIzIiB5PSI0IiB3aWR0aD0iMTgiIGhlaWdodD0iMTYiIHJ4PSIyLjUiLz48cGF0aCBkPSJNNyA5LjVsMyAyLjUtMyAyLjVNMTIuNSAxNWg0LjUiLz48L3N2Zz4%3D" alt="NetExec" /> <img src="https://img.shields.io/badge/-OSINT%20%2F%20CTF-0B0E14?style=flat-square&labelColor=B4BCC8&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIj48Y2lyY2xlIGN4PSIxMC41IiBjeT0iMTAuNSIgcj0iNi41Ii8%2BPHBhdGggZD0iTTE1LjUgMTUuNUwyMSAyMU0xMC41IDd2N003IDEwLjVoNyIvPjwvc3ZnPg%3D%3D" alt="OSINT / CTF" /></td>
  </tr>
  <tr>
    <td><strong>Lab &amp; Hardening</strong></td>
    <td><img src="https://img.shields.io/badge/-VMware%20%28Isolated%20Host--Only%20Labs%29-0B0E14?style=flat-square&labelColor=D0D7DE&logo=vmware&logoColor=0B0E14" alt="VMware (Isolated Host-Only Labs)" /> <img src="https://img.shields.io/badge/-Win32%20Process%20Mitigations-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTEyIDJsNyAzdjZjMCA1LTMgOS03IDExLTQtMi03LTYtNy0xMVY1bDctM3oiLz48cmVjdCB4PSI5LjUiIHk9IjEwLjUiIHdpZHRoPSI1IiBoZWlnaHQ9IjQuMiIgcng9IjEiIGZpbGw9IiMwQjBFMTQiLz48cGF0aCBkPSJNMTAuNSAxMC41VjlhMS41IDEuNSAwIDAgMSAzIDB2MS41Ii8%2BPC9zdmc%2B" alt="Win32 Process Mitigations" /> <img src="https://img.shields.io/badge/-Build%20Provenance%20%2F%20SHA256-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNOSA0djE2TTE1IDR2MTZNNCA5aDE2TTQgMTVoMTYiLz48L3N2Zz4%3D" alt="Build Provenance / SHA256" /></td>
  </tr>
</table>

<p align="center">
  <img src="./assets/domains.svg" alt="Core AI Engineering Domains: RAG Architectures, Vector Search, Prompt Engineering" width="100%" />
</p>

## Currently Exploring

- **Local LLM Serving, RAG &amp; AI Red Teaming:** hybrid retrieval pipelines (`campusmind` / `tg-study-rag` + offline `search_cli.py`) over local `llama-server` / LM Studio endpoints paired with adversarial evaluation (`Garak`, `Promptfoo`).
- **Async Backends &amp; Isolated Security Labs:** high-throughput `FastAPI` + `PostgreSQL` / `asyncpg` services alongside network/AD recon (`Nmap`, `BloodHound`, `NetExec`) inside isolated `Parrot OS` + Linux `VMware` Host-Only labs.
- **Native Systems &amp; Binary Hardening:** zero-dependency `Rust` / `C++` utilities (`batt-tray` tray + `--json`/`--watch` CLI), `.NET 10` ONNX desktop vision (`ChGhost`), Win32 process mitigation policies, and attested release provenance (`SHA256SUMS`).

<p align="center">
  <img src="./assets/footer.svg" alt="fawk-qp footer" width="100%" />
</p>

<p align="center">
  <img src="./assets/banner-naga.png" alt="fawk-qp Naga monochrome footer banner" width="100%" />
</p>
