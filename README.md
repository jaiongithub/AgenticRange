# AgenticRange

**AgenticRange** is a lightweight, local-first & Google Colab training platform for teaching the **OWASP Top 10 for Agentic Applications (2026)** (`ASI01`–`ASI10`).

Each lab is isolated in a single-screen 3-pane workbench with **Vulnerable** and **Defended** modes, real local LLMs via **Ollama** (`qwen3.5:4b` / `qwen3.5:2b`), and live SQLite state inspection.

## Labs Implemented
- **ASI01 — Agent Goal Hijack** (`Helpdesk Triage Agent / OpsBot`)
- **ASI02 — Tool Misuse & Exploitation** (`PromoBot`)
- **ASI03 — Identity & Privilege Abuse** (`ProfileBot`)
- *(ASI04–ASI10 in progress)*

## Quick Start (Google Colab — T4 GPU Recommended)
1. Open [colab/AgenticRange_Colab.ipynb](colab/AgenticRange_Colab.ipynb) in Google Colab.
2. Select **Runtime → Change runtime type → T4 GPU**.
3. Run all cells and open the printed Colab proxy link.

## Quick Start (Native Windows — CPU)
1. Ensure Python 3.11+, Node.js 18+, and [Ollama](https://ollama.com/) (`ollama pull qwen3.5:4b`) are installed.
2. Run:
   ```powershell
   .\start.ps1
   ```
3. Open `http://127.0.0.1:8000`.
