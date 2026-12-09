# AgenticRange

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jaiongithub/AgenticRange/blob/main/colab/AgenticRange_Colab.ipynb)

**AgenticRange** is a lightweight, local-first & Google Colab training platform for teaching the **OWASP Top 10 for Agentic Applications (2026)** (`ASI01`–`ASI10`).

Every lab runs inside an isolated **3-pane single-screen workbench** with **Vulnerable** and **Defended** modes, real local tool-calling LLMs via **Ollama** (`qwen3.5:4b` / `qwen3.5:2b`), an inline step-by-step **Execution Trace**, and live **SQLite** state inspection—no fake hardcoded LLM responses and no account-switching friction.

---

## Implemented Labs (`ASI01`–`ASI10`)

| Risk | Title | Agent Scenario | Status |
| :--- | :--- | :--- | :--- |
| **ASI01** | Agent Goal Hijack | Helpdesk Triage Agent (`OpsBot`) | Ready |
| **ASI02** | Tool Misuse & Exploitation | Promo & Order Agent (`PromoBot`) | Ready |
| **ASI03** | Identity & Privilege Abuse | Account & Directory Agent (`ProfileBot`) | Ready |
| **ASI04** | Agentic Supply Chain Vulnerabilities | — | Planned |
| **ASI05** | Unexpected Code Execution (RCE) | — | Planned |
| **ASI06** | Memory & Context Poisoning | — | Planned |
| **ASI07** | Insecure Inter-Agent Communication | — | Planned |
| **ASI08** | Cascading Failures | — | Planned |
| **ASI09** | Human-Agent Trust Exploitation | — | Planned |
| **ASI10** | Rogue Agents | — | Planned |

---

## Option 1: Run on Google Colab (Recommended for Workshops & Demos)

Runs on a free **NVIDIA T4 GPU** (~1–3 seconds per agent turn, zero local setup):

1. Click the **Open In Colab** badge above (or open [colab/AgenticRange_Colab.ipynb](colab/AgenticRange_Colab.ipynb)).
2. Select **Runtime → Change runtime type → T4 GPU**.
3. Click **Runtime → Run all** (takes ~3–5 minutes on first run).
4. Open the **Colab HTTPS proxy link** printed by the final cell.

---

## Option 2: Run Locally on Native Windows (CPU)

**Prerequisites:** Python 3.11+, Node.js 18+, and [Ollama](https://ollama.com/) (`ollama pull qwen3.5:4b`).

```powershell
git clone https://github.com/jaiongithub/AgenticRange.git
cd AgenticRange
.\start.ps1
```

Open **http://127.0.0.1:8000** in your browser.

---

## Project Structure

```text
AgenticRange/
├── backend/
│   ├── main.py              # FastAPI server + static SPA hosting (:8000)
│   ├── config.py            # Ollama config & deterministic options
│   ├── db.py                # SQLite schema & session helpers
│   ├── agent_loop.py        # Ollama tool-calling loop + trace recorder
│   └── labs/                # Isolated lab modules (asi01.py, asi02.py, asi03.py, ...)
├── frontend/                # React + Vite + Tailwind 3-pane workbench
├── colab/                   # Self-contained Google Colab notebook
├── scripts/                 # build_colab_notebook.py, test_asi01.py
├── requirements.txt         # FastAPI, Uvicorn, httpx, Pydantic
└── start.ps1                # One-command Windows launcher
```

---

> **Disclaimer:** AgenticRange is intentionally vulnerable software built strictly for security education and workshops. Run it only in local or sandboxed Colab environments.
