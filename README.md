<p align="center">
  <img src="./assets/banner.jpg" alt="fawk-qp banner" width="100%" />
</p>

# fawk-qp

**Ivan** · AI Engineering · Backend Architecture · Systems Programming  
ITMO University (`09.03.04`, Artificial Intelligence Engineering) · Saint Petersburg

I dissect systems down to the OS and protocol layer, design clean architectures without dependency bloat, and build applied tools across ML inference, asynchronous backends, and native desktop software.

---

### Selected Engineering Work

<table>
  <thead>
    <tr>
      <th align="left" width="22%">Project</th>
      <th align="left" width="54%">Architecture &amp; Engineering Highlights</th>
      <th align="left" width="24%">Stack</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td valign="top">
        <a href="https://github.com/fawk-qp/batt-tray"><strong>batt-tray</strong></a><br/>
        <sub><code>v1.4.0</code> · MIT</sub>
      </td>
      <td valign="top">
        Lightweight wireless peripheral battery monitor for Windows &amp; Linux with parallel zero-dependency native implementations (~2–5 MB RAM footprint).<br/><br/>
        • <strong>Windows:</strong> PnP/BLE GATT (<code>0x180F</code>) &amp; 2.4 GHz vendor HID (Logitech HID++ 2.0, Razer, CompX/VGN), GDI tray rendering, <code>PerMonitorV2</code> DPI, <code>EcoQoS</code>, working-set trimming, and <code>SetProcessMitigationPolicy</code> hardening.<br/>
        • <strong>Linux:</strong> Raw <code>libdbus-1</code> StatusNotifierItem &amp; DBusMenu (no GTK/Qt), UPower, BlueZ, <code>hidpp_battery_*</code>, and Apple Continuity BLE (<code>0x004C</code>).<br/>
        • <strong>Delivery:</strong> Cross-platform CI with C++/Rust unit tests, <code>SHA256SUMS</code>, GitHub build provenance attestation, and Scoop / Winget / AUR packaging.
      </td>
      <td valign="top">
        <code>Rust</code> · <code>C++17</code><br/>
        <code>Win32 API</code> · <code>libdbus</code><br/>
        <code>HID / BLE</code><br/>
        <code>GitHub Actions</code>
      </td>
    </tr>
    <tr>
      <td valign="top">
        <a href="https://github.com/fawk-qp/ChGhost"><strong>ChGhost</strong></a><br/>
        <sub><code>v2.3.1</code></sub>
      </td>
      <td valign="top">
        Windows x64 click-through chess board recognition and position analysis overlay.<br/><br/>
        • <strong>Inference:</strong> Real-time piece classification via a compact <code>~0.46 MB</code> ONNX model (<code>pieces_48x48_tiny.onnx</code>) with dirty-square gating, frame caching, and template fallback, trained via a Python PyTorch/ONNX pipeline.<br/>
        • <strong>Engine &amp; UI:</strong> Layered <code>PerMonitorV2</code> WPF overlay (<code>WDA_EXCLUDEFROMCAPTURE</code>), FEN legality validator, async Stockfish UCI inside a Win32 Job Object with idle unload, and a 14-module xUnit test suite.
      </td>
      <td valign="top">
        <code>C#</code> · <code>.NET 10</code> · <code>WPF</code><br/>
        <code>ONNX Runtime</code><br/>
        <code>PyTorch</code> · <code>Stockfish UCI</code><br/>
        <code>xUnit</code>
      </td>
    </tr>
    <tr>
      <td valign="top">
        <a href="https://github.com/fawk-qp/campusmind"><strong>CampusMind</strong></a>
      </td>
      <td valign="top">
        Full-stack asynchronous AI knowledge platform with Telegram chat ingestion and retrieval-augmented generation (RAG).<br/><br/>
        • Layered repository/DI backend in FastAPI with strict <code>mypy</code> typing, async PostgreSQL (<code>asyncpg</code> / SQLAlchemy 2), and Alembic schema migrations.<br/>
        • Telethon ingestion worker, message chunking, vector search abstraction, pluggable LLM providers, and a React/Vite web client.
      </td>
      <td valign="top">
        <code>Python</code> · <code>FastAPI</code><br/>
        <code>PostgreSQL</code> · <code>asyncpg</code><br/>
        <code>SQLAlchemy</code> · <code>Alembic</code><br/>
        <code>Telethon</code> · <code>React</code> · <code>Vite</code>
      </td>
    </tr>
    <tr>
      <td valign="top">
        <a href="https://github.com/fawk-qp/Neuro_Project"><strong>Neuro_Project</strong></a>
      </td>
      <td valign="top">
        EEG neural signal processing and operator cognitive state classification toolkit (<code>Relax</code>, <code>Concentration</code>, <code>Mental Fatigue</code>).<br/><br/>
        • Welch spectral band-power analysis (<code>δ</code>, <code>θ</code>, <code>α</code>, <code>β</code>, <code>γ</code>), subject-wise <code>GroupKFold</code> validation to prevent data leakage, PyTorch/scikit-learn modeling, and SHAP feature attribution.<br/>
        • Multi-container FastAPI inference service and interactive Streamlit dashboard orchestrated via Docker Compose.
      </td>
      <td valign="top">
        <code>Python</code> · <code>PyTorch</code> · <code>MNE</code><br/>
        <code>scikit-learn</code> · <code>SHAP</code><br/>
        <code>FastAPI</code> · <code>Streamlit</code><br/>
        <code>Docker Compose</code>
      </td>
    </tr>
  </tbody>
</table>

<table>
  <tr>
    <td width="50%" align="center">
      <a href="https://github.com/fawk-qp/batt-tray">
        <img src="https://github-readme-stats.vercel.app/api/pin/?username=fawk-qp&repo=batt-tray&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=00e5ff&icon_color=ff4ecd&text_color=c9d1d9" alt="batt-tray — Lightweight native wireless peripheral battery monitor for Windows & Linux" width="100%" />
      </a><br/>
      <sub><a href="https://github.com/fawk-qp/batt-tray">fawk-qp/batt-tray</a></sub>
    </td>
    <td width="50%" align="center">
      <a href="https://github.com/fawk-qp/ChGhost">
        <img src="https://github-readme-stats.vercel.app/api/pin/?username=fawk-qp&repo=ChGhost&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=00e5ff&icon_color=ff4ecd&text_color=c9d1d9" alt="ChGhost — Windows x64 WPF chess overlay with ONNX recognition and Stockfish" width="100%" />
      </a><br/>
      <sub><a href="https://github.com/fawk-qp/ChGhost">fawk-qp/ChGhost</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="https://github.com/fawk-qp/campusmind">
        <img src="https://github-readme-stats.vercel.app/api/pin/?username=fawk-qp&repo=campusmind&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=00e5ff&icon_color=ff4ecd&text_color=c9d1d9" alt="CampusMind — Full-stack AI knowledge platform with RAG and Telegram ingestion" width="100%" />
      </a><br/>
      <sub><a href="https://github.com/fawk-qp/campusmind">fawk-qp/campusmind</a></sub>
    </td>
    <td width="50%" align="center">
      <a href="https://github.com/fawk-qp/Neuro_Project">
        <img src="https://github-readme-stats.vercel.app/api/pin/?username=fawk-qp&repo=Neuro_Project&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=00e5ff&icon_color=ff4ecd&text_color=c9d1d9" alt="Neuro_Project — EEG neural signal processing and mental state classification" width="100%" />
      </a><br/>
      <sub><a href="https://github.com/fawk-qp/Neuro_Project">fawk-qp/Neuro_Project</a></sub>
    </td>
  </tr>
</table>

Also public: [**`financial_exchange`**](https://github.com/fawk-qp/financial_exchange) — algorithmic Modern Portfolio Theory (MPT) analyzer & Telegram bot coupling a native **C++ (`pybind11` / CMake)** covariance and Sharpe optimization engine with **Python** and **Tinkoff Invest API**.

---

### Tech Stack

<table>
  <tbody>
    <tr>
      <td width="22%"><strong>Languages</strong></td>
      <td>
        <img src="https://img.shields.io/badge/Python-161b22?style=flat-square&logo=python&logoColor=00e5ff" alt="Python" />
        <img src="https://img.shields.io/badge/C%23-161b22?style=flat-square&logo=dotnet&logoColor=ff4ecd" alt="C#" />
        <img src="https://img.shields.io/badge/Rust-161b22?style=flat-square&logo=rust&logoColor=00e5ff" alt="Rust" />
        <img src="https://img.shields.io/badge/C%2B%2B-161b22?style=flat-square&logo=cplusplus&logoColor=ff4ecd" alt="C++" />
        <img src="https://img.shields.io/badge/SQL-161b22?style=flat-square&logo=postgresql&logoColor=00e5ff" alt="SQL" />
      </td>
    </tr>
    <tr>
      <td><strong>Backend &amp; Data</strong></td>
      <td>
        <img src="https://img.shields.io/badge/FastAPI-161b22?style=flat-square&logo=fastapi&logoColor=00e5ff" alt="FastAPI" />
        <img src="https://img.shields.io/badge/PostgreSQL-161b22?style=flat-square&logo=postgresql&logoColor=00e5ff" alt="PostgreSQL" />
        <img src="https://img.shields.io/badge/SQLite-161b22?style=flat-square&logo=sqlite&logoColor=00e5ff" alt="SQLite" />
        <img src="https://img.shields.io/badge/SQLAlchemy-161b22?style=flat-square&logo=sqlalchemy&logoColor=ff4ecd" alt="SQLAlchemy" />
        <img src="https://img.shields.io/badge/-asyncpg-161b22?style=flat-square&labelColor=00e5ff" alt="asyncpg" />
        <img src="https://img.shields.io/badge/-Alembic-161b22?style=flat-square&labelColor=ff4ecd" alt="Alembic" />
        <img src="https://img.shields.io/badge/Telegram_Bot_API-161b22?style=flat-square&logo=telegram&logoColor=00e5ff" alt="Telegram Bot API" />
      </td>
    </tr>
    <tr>
      <td><strong>AI / ML / Inference</strong></td>
      <td>
        <img src="https://img.shields.io/badge/ONNX_Runtime-161b22?style=flat-square&logo=onnx&logoColor=00e5ff" alt="ONNX Runtime" />
        <img src="https://img.shields.io/badge/PyTorch-161b22?style=flat-square&logo=pytorch&logoColor=ff4ecd" alt="PyTorch" />
        <img src="https://img.shields.io/badge/-RAG_Architectures-161b22?style=flat-square&labelColor=00e5ff" alt="RAG Architectures" />
        <img src="https://img.shields.io/badge/-Vector_Search-161b22?style=flat-square&labelColor=ff4ecd" alt="Vector Search" />
        <img src="https://img.shields.io/badge/-llama--server_%2F_LM_Studio-161b22?style=flat-square&labelColor=00e5ff" alt="llama-server / LM Studio" />
        <img src="https://img.shields.io/badge/-Prompt_Engineering-161b22?style=flat-square&labelColor=ff4ecd" alt="Prompt Engineering" />
      </td>
    </tr>
    <tr>
      <td><strong>Systems &amp; Desktop</strong></td>
      <td>
        <img src="https://img.shields.io/badge/-Win32_API-161b22?style=flat-square&labelColor=00e5ff" alt="Win32 API" />
        <img src="https://img.shields.io/badge/D--Bus_%2F_HID_%2F_BLE-161b22?style=flat-square&logo=bluetooth&logoColor=00e5ff" alt="D-Bus / HID / BLE" />
        <img src="https://img.shields.io/badge/.NET_WPF-161b22?style=flat-square&logo=dotnet&logoColor=ff4ecd" alt=".NET WPF" />
        <img src="https://img.shields.io/badge/PyQt5-161b22?style=flat-square&logo=qt&logoColor=00e5ff" alt="PyQt5" />
      </td>
    </tr>
    <tr>
      <td><strong>Infra &amp; Tools</strong></td>
      <td>
        <img src="https://img.shields.io/badge/Docker-161b22?style=flat-square&logo=docker&logoColor=00e5ff" alt="Docker" />
        <img src="https://img.shields.io/badge/Git-161b22?style=flat-square&logo=git&logoColor=ff4ecd" alt="Git" />
        <img src="https://img.shields.io/badge/GitHub_Actions-161b22?style=flat-square&logo=githubactions&logoColor=00e5ff" alt="GitHub Actions" />
        <img src="https://img.shields.io/badge/Linux-161b22?style=flat-square&logo=linux&logoColor=ff4ecd" alt="Linux" />
        <img src="https://img.shields.io/badge/VMware_Labs-161b22?style=flat-square&logo=vmware&logoColor=00e5ff" alt="VMware Labs" />
      </td>
    </tr>
    <tr>
      <td><strong>Supporting</strong></td>
      <td>
        <img src="https://img.shields.io/badge/React-161b22?style=flat-square&logo=react&logoColor=00e5ff" alt="React" />
        <img src="https://img.shields.io/badge/Vite-161b22?style=flat-square&logo=vite&logoColor=ff4ecd" alt="Vite" />
        <img src="https://img.shields.io/badge/HTML%2FCSS-161b22?style=flat-square&logo=html5&logoColor=00e5ff" alt="HTML/CSS" />
        <img src="https://img.shields.io/badge/Flask-161b22?style=flat-square&logo=flask&logoColor=ff4ecd" alt="Flask" />
        <img src="https://img.shields.io/badge/Streamlit-161b22?style=flat-square&logo=streamlit&logoColor=00e5ff" alt="Streamlit" />
        <img src="https://img.shields.io/badge/-Pillow-161b22?style=flat-square&labelColor=ff4ecd" alt="Pillow" />
        <img src="https://img.shields.io/badge/-Tinkoff_Invest_API-161b22?style=flat-square&labelColor=00e5ff" alt="Tinkoff Invest API" />
      </td>
    </tr>
  </tbody>
</table>

---

### Currently Exploring

- **Low-level systems & protocol tooling in Rust / C++:** zero-dependency native utilities, raw OS IPC, HID/BLE device protocols, and process security hardening.
- **Applied inference & RAG systems:** local LLM serving (`llama-server` / LM Studio), structured retrieval pipelines, and compact sub-megabyte ONNX models for real-time desktop CV.
- **Isolated Linux networking labs & reproducible builds:** containerized services, VMware network/OS lab environments, and automated cross-platform binary provenance.

---

### Links

- **GitHub:** [github.com/fawk-qp](https://github.com/fawk-qp)
- **Email:** [habirovrad@gmail.com](mailto:habirovrad@gmail.com)
