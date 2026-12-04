<p align="center">
  <img src="./assets/banner-hero-tree.png" alt="Radim — fawk-qp hero banner" width="100%" />
</p>

<p align="center">
  <strong>Radim</strong> · AI Engineering · Backend Architecture · Systems &amp; Security<br/>
  ITMO University (SE &amp; CS), Saint Petersburg · Local LLM retrieval, async backends, security labs, and native utilities.
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/campusmind">campusmind</a> searches an offline Telegram study-chat corpus from the command line.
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

<p align="center">
  <a href="./assets/repo-telemetry.svg"><img src="./assets/repo-telemetry.svg" alt="Repository commit snapshot" width="415" /></a>
  <a href="./assets/lang-streak.svg"><img src="./assets/lang-streak.svg" alt="Language mix and contribution streak" width="415" /></a>
</p>

<p align="center">
  <img src="./assets/activity-graph.svg" alt="Contribution Pulse and Activity Heatmap" width="100%" />
</p>

<p align="center">
  <img src="./assets/echidna_banner.webp" alt="Echidna from Re:Zero in a monochrome field of flowers" width="100%" />
</p>

## Selected Engineering Work

<p align="center">
  <a href="https://github.com/fawk-qp/batt-tray"><img src="./assets/card-batt-tray.svg" alt="batt-tray repository card" width="415" /></a>
  <a href="https://github.com/fawk-qp/ChGhost"><img src="./assets/card-chghost.svg" alt="ChGhost repository card" width="415" /></a>
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/campusmind"><img src="./assets/card-campusmind.svg" alt="campusmind repository card" width="415" /></a>
  <a href="https://github.com/fawk-qp/Neuro_Project"><img src="./assets/card-neuro.svg" alt="Neuro_Project repository card" width="415" /></a>
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/financial_exchange"><img src="./assets/card-financial.svg" alt="financial_exchange repository card" width="415" /></a>
  <a href="./assets/card-benchmarks.svg"><img src="./assets/card-benchmarks.svg" alt="Reported project metrics" width="415" /></a>
</p>

| Project | Stack | Engineering focus |
| :--- | :--- | :--- |
| [**batt-tray**](https://github.com/fawk-qp/batt-tray) | Rust · C++17 · Win32 · libdbus | Read HID and BLE battery levels from the tray or stream changes with `--watch`. |
| [**ChGhost**](https://github.com/fawk-qp/ChGhost) | C# · WPF · ONNX Runtime · Stockfish | Recognize pieces on screen and draw engine suggestions on a click-through overlay. |
| [**campusmind**](https://github.com/fawk-qp/campusmind) | FastAPI · PostgreSQL · Telethon · React | Ingest Telegram study chats asynchronously or try `scripts/search_cli.py` with the offline demo corpus. |
| [**Neuro_Project**](https://github.com/fawk-qp/Neuro_Project) | XGBoost · SciPy · FastAPI · Streamlit | Explore EEG rhythm spectra with Welch’s method and a deterministic synthetic EEG demo. |
| [**financial_exchange**](https://github.com/fawk-qp/financial_exchange) | C++17 · pybind11 · Python · SciPy | Explore the efficient frontier and compare `portfolio_core` with SciPy SLSQP. |

- **batt-tray:** The v1.4.0 Windows x64 release binary is **280,064 bytes (273.5 KiB)**, verified by SHA-256. CI verified 17 Windows and 2 Linux Rust tests, plus 8 Windows and 3 Linux C++ checks. These are CI results, not local runs with MSVC `link.exe` or a Linux test runner.
- **financial_exchange:** Offline `pytest`: **30 passed, 30 subtests passed in 1.65s**. The Windows Release build of `portfolio_core` ran all three CLI smoke modes (Sharpe, target return, target volatility); CTest reported no targets.
- **Optimizer benchmark:** Run `python bench_optimizer.py --assets 5 --iters 3 --returns 100 --compare` with SciPy and the Windows Release `portfolio_core` module available. Both backends receive the same offline inputs: 5 assets and 100 return observations, with 3 benchmark iterations. The timings compare different algorithms under those conditions.

<p align="center">
  <img src="./assets/divider.svg" alt="" width="100%" />
</p>

## Tech Stack & Core Architecture

<p align="center">
  <img src="https://img.shields.io/badge/-Python-0B0E14?style=flat-square&labelColor=D0D7DE&logo=python&logoColor=0B0E14" alt="Python" />
  <img src="https://img.shields.io/badge/-C%23-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIj48cGF0aCBkPSJNMTIgMkwyMC41IDdWMTdMMTIgMjJMMy41IDE3VjdMMTIgMloiLz48cGF0aCBkPSJNMTAuNSA5LjJBMy4yIDMuMiAwIDEgMCAxMC41IDE0LjgiLz48cGF0aCBkPSJNMTQuNSA5LjVWMTQuNU0xNy4yIDkuNVYxNC41TTEzLjMgMTFIMTguNE0xMy4zIDEzSDE4LjQiLz48L3N2Zz4%3D" alt="C#" />
  <img src="https://img.shields.io/badge/-Rust-0B0E14?style=flat-square&labelColor=D0D7DE&logo=rust&logoColor=0B0E14" alt="Rust" />
  <img src="https://img.shields.io/badge/-C%2B%2B-0B0E14?style=flat-square&labelColor=D0D7DE&logo=cplusplus&logoColor=0B0E14" alt="C++" />
  <img src="https://img.shields.io/badge/-FastAPI-0B0E14?style=flat-square&labelColor=B4BCC8&logo=fastapi&logoColor=0B0E14" alt="FastAPI" />
  <img src="https://img.shields.io/badge/-PostgreSQL-0B0E14?style=flat-square&labelColor=B4BCC8&logo=postgresql&logoColor=0B0E14" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/-SQLAlchemy-0B0E14?style=flat-square&labelColor=B4BCC8&logo=sqlalchemy&logoColor=0B0E14" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/-Telethon-0B0E14?style=flat-square&labelColor=B4BCC8&logo=telegram&logoColor=0B0E14" alt="Telethon" />
  <img src="https://img.shields.io/badge/-ONNX%20Runtime-0B0E14?style=flat-square&labelColor=D0D7DE&logo=onnx&logoColor=0B0E14" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/-XGBoost%20%2F%20SciPy-0B0E14?style=flat-square&labelColor=D0D7DE&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMEIwRTE0IiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMiAxMmgzLjVsMi02IDMgMTIgMy0xMCAyLjIgNi41IDIuMy0yLjVIMjIiLz48L3N2Zz4%3D" alt="XGBoost / SciPy" />
  <img src="https://img.shields.io/badge/-.NET%2010%20WPF-0B0E14?style=flat-square&labelColor=B4BCC8&logo=dotnet&logoColor=0B0E14" alt=".NET 10 WPF" />
  <img src="https://img.shields.io/badge/-React-0B0E14?style=flat-square&labelColor=8B949E&logo=react&logoColor=0B0E14" alt="React" />
  <img src="https://img.shields.io/badge/-Vite-0B0E14?style=flat-square&labelColor=8B949E&logo=vite&logoColor=0B0E14" alt="Vite" />
  <img src="https://img.shields.io/badge/-Streamlit-0B0E14?style=flat-square&labelColor=8B949E&logo=streamlit&logoColor=0B0E14" alt="Streamlit" />
</p>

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
