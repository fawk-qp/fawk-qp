<p align="center">
  <img src="./assets/banner-hero-tree.png" alt="Radim — fawk-qp hero banner" width="100%" />
</p>

<h1 align="center">Radim · fawk-qp</h1>

<p align="center">
  <strong>AI Engineering · Backend Architecture · Systems &amp; Security</strong>

  ITMO University, Saint Petersburg · local LLM retrieval, async backends, native utilities, and isolated security labs.
</p>

<p align="center">
  <a href="https://github.com/fawk-qp">
    <img src="https://img.shields.io/badge/GitHub-%40fawk--qp-242933?style=flat-square&labelColor=0D1117&logo=github&logoColor=F2F4F8" alt="GitHub @fawk-qp" />
  </a>
  &nbsp;
  <a href="https://t.me/fawkqp">
    <img src="https://img.shields.io/badge/Telegram-%40fawkqp-242933?style=flat-square&labelColor=0D1117&logo=telegram&logoColor=F2F4F8" alt="Telegram @fawkqp" />
  </a>
</p>

<p align="center">
  <sub>
    Building retrieval systems, async APIs, desktop tools, and security-minded native utilities.
  </sub>
</p>

<p align="center">
  <img src="./assets/divider.svg" alt="" width="100%" />
</p>

Featured Work

<p align="center">
  <a href="https://github.com/fawk-qp/campusmind">
    <img src="./assets/card-campusmind.svg" alt="campusmind repository card" width="415" />
  </a>
  <a href="https://github.com/fawk-qp/ChGhost">
    <img src="./assets/card-chghost.svg" alt="ChGhost repository card" width="415" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/fawk-qp/batt-tray">
    <img src="./assets/card-batt-tray.svg" alt="batt-tray repository card" width="415" />
  </a>
  <a href="https://github.com/fawk-qp/financial_exchange">
    <img src="./assets/card-financial.svg" alt="financial_exchange repository card" width="415" />
  </a>
</p>

Project	What it does	Stack
campusmind (https://github.com/fawk-qp/campusmind)	Searches an offline Telegram study-chat corpus from CLI and supports async ingestion pipelines.	FastAPI · PostgreSQL · Telethon · React
ChGhost (https://github.com/fawk-qp/ChGhost)	Recognizes chess pieces on screen and draws Stockfish suggestions on a click-through overlay.	C# · WPF · ONNX Runtime · Stockfish
batt-tray (https://github.com/fawk-qp/batt-tray)	Reads HID and BLE battery levels from the tray or streams changes with --watch.	Rust · C++17 · Win32 · libdbus
financial_exchange (https://github.com/fawk-qp/financial_exchange)	Explores efficient-frontier optimization and compares portfolio_core with SciPy SLSQP.	C++17 · pybind11 · Python · SciPy
Neuro_Project (https://github.com/fawk-qp/Neuro_Project)	Explores EEG rhythm spectra with Welch’s method and a deterministic synthetic EEG demo.	XGBoost · SciPy · FastAPI · Streamlit

<p align="center">
  <img src="./assets/echidna_banner.webp" alt="Echidna from Re:Zero in a monochrome field of flowers" width="100%" />
</p>

Engineering Focus

<table>
  <tr>
    <td width="33%" valign="top">
      <strong>AI &amp; Retrieval</strong>

      Local LLM endpoints, hybrid search, metadata routing, context assembly, citation-aware retrieval, and prompt constraints.
    </td>
    <td width="33%" valign="top">
      <strong>Backend Systems</strong>

      Async FastAPI services, PostgreSQL pipelines, ingestion workers, CLI tooling, deterministic demos, and testable architecture.
    </td>
    <td width="33%" valign="top">
      <strong>Systems &amp; Security</strong>

      Rust / C++ utilities, Win32 APIs, release provenance, SHA-256 verification, isolated labs, and hardening experiments.
    </td>
  </tr>
</table>

Project Notes

• campusmind focuses on local retrieval over Telegram study-chat data: async ingestion, offline demo corpus, CLI search, and backend-first architecture.
• ChGhost combines desktop UI, screen recognition, ONNX inference, and Stockfish analysis in a Windows overlay workflow.
• batt-tray ships a compact Windows x64 release binary: 280,064 bytes / 273.5 KiB, verified by SHA-256.
• financial_exchange includes offline optimizer checks: 30 pytest cases + 30 subtests passed in 1.65s.
• Optimizer benchmark compares SciPy and the Windows Release portfolio_core module on the same offline inputs: 5 assets, 100 return observations, 3 benchmark iterations.

<p align="center">
  <img src="./assets/divider.svg" alt="" width="100%" />
</p>

Stack

<p align="center">
  <picture>
    <source media="(max-width: 700px)" srcset="./assets/stack-mobile.svg" />
    <img src="./assets/stack.svg" width="100%" alt="Languages: Python, C#, Rust, C++, SQL, JavaScript, TypeScript. Backend &amp; Data: FastAPI, PostgreSQL, SQLAlchemy, asyncpg, Alembic, SQLite, Telethon. AI / ML / Inference: PyTorch, ONNX Runtime, llama-server / LM Studio, MNE / SHAP, XGBoost / SciPy. Systems &amp; Desktop: .NET 10 WPF, Win32 API, Bluetooth, Qt. Frontend &amp; Supporting: Vue.js, React, Vite, HTML5, CSS3, Flask, Streamlit, Pillow, Tinkoff Invest API. Infra &amp; Tools: Docker, Git, GitHub Actions, Linux, VMware." />
  </picture>
</p>

AI Architecture

<p align="center">
  <picture>
    <source media="(max-width: 700px)" srcset="./assets/domains-mobile.svg" />
    <img src="./assets/domains.svg" width="100%" alt="RAG Architectures: route chunks by metadata and assemble context with citations. FastAPI + async PostgreSQL pipelines. Vector Search: index dense embeddings and combine lexical filters with semantic scores for low-latency multi-tenant retrieval. Prompt Engineering: set JSON constraints and guardrails. Budget context for local models. llama-server / LM Studio tuning." />
  </picture>
</p>

Security & Red Teaming

<p align="center">
  <picture>
    <source media="(max-width: 700px)" srcset="./assets/security-stack-mobile.svg" />
    <img src="./assets/security-stack.svg" width="100%" alt="AI Security &amp; Red Teaming: Garak, Promptfoo. Pentest &amp; Network Recon: Parrot OS, Nmap, BloodHound, NetExec, OSINT / CTF. Lab &amp; Hardening: VMware isolated host-only labs, Win32 process mitigations, build provenance, SHA256." />
  </picture>
</p>

Telemetry

<p align="center">
  <a href="./assets/repo-telemetry.svg">
    <img src="./assets/repo-telemetry.svg" alt="Repository commit snapshot" width="415" />
  </a>
  <a href="./assets/lang-streak.svg">
    <img src="./assets/lang-streak.svg" alt="Language mix and contribution streak" width="415" />
  </a>
</p>

<p align="center">
  <img src="./assets/activity-graph.svg" alt="Contribution Pulse and Activity Heatmap" width="100%" />
</p>

Currently Exploring

• Local LLM serving and RAG: hybrid retrieval pipelines over local llama-server / LM Studio endpoints, offline corpora, and citation-aware context assembly.
• Async backends: FastAPI, PostgreSQL, asyncpg, ingestion jobs, reproducible demos, and API-first project structure.
• AI security and red teaming: Garak, Promptfoo, prompt constraints, adversarial checks, and isolated lab workflows.
• Native systems: compact Rust / C++ tools, Win32 APIs, tray utilities, CLI modes, release hashes, and binary hardening.

<p align="center">
  <img src="./assets/footer.svg" alt="fawk-qp footer" width="100%" />
</p>

<p align="center">
  <img src="./assets/banner-naga.png" alt="fawk-qp Naga monochrome footer banner" width="100%" />
</p>
