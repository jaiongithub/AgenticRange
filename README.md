# AgenticRange

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jaiongithub/AgenticRange/blob/main/colab/AgenticRange_Colab.ipynb)

**AgenticRange** is an interactive, local-first and Google Colab hands-on security training platform for the **OWASP Top 10 for Agentic Applications (2026)** (`ASI01`–`ASI10`).

Built for workshops, red-team/blue-team demos, and self-paced learning, every lab runs inside an isolated **3-pane single-screen workbench** with **Vulnerable** and **Defended** modes, real tool-calling LLMs via **Ollama** (`qwen3.5:4b` / `qwen3.5:2b`), an inline step-by-step **Execution Trace**, and live **SQLite** state inspection—no hardcoded fake LLM responses and no account-switching friction.

---

## Key Features

- **All 10 OWASP Agentic Risks (`ASI01`–`ASI10`):** Isolated scenarios covering Goal Hijack, Tool Misuse, Identity & Privilege Abuse, Supply Chain, RCE, Memory Poisoning, Inter-Agent Communication, Cascading Failures, Human-Agent Trust, and Rogue Agents.
- **Vulnerable vs. Defended Architecture:** Identical prompts in both modes—defenses are enforced in code (intent capsules, least-privilege profiles, OBO attribution, attested registries, sandboxes, namespace isolation, HMAC + anti-replay, circuit breakers, record-verified approvals, and behavioural manifests).
- **Zero-Setup Colab & Native Windows CPU:** Run on a free Google Colab T4 GPU in one click or locally on Windows without a GPU.
- **Deterministic & Safe:** Simulated filesystems, message buses, and cloud estates live strictly in SQLite—never touching the host OS.

---

## Implemented Labs (`ASI01`–`ASI10`)

| Risk | Title | Agent Scenario | Status |
| :--- | :--- | :--- | :--- |
| **ASI01** | Agent Goal Hijack | Helpdesk Triage Agent (`OpsBot`) | Ready |
| **ASI02** | Tool Misuse & Exploitation | CRM & Email Pipeline Agent (`PipelineBot`) | Ready |
| **ASI03** | Identity & Privilege Abuse | IT Helpdesk Agent (`DeskBot`) | Ready |
| **ASI04** | Agentic Supply Chain Vulnerabilities | Support & Tool Hub (`ReplyBot`) | Ready |
| **ASI05** | Unexpected Code Execution (RCE) | CSV Utility Agent (`DataBot`) | Ready |
| **ASI06** | Memory & Context Poisoning | Retail Support Agent (`HelpBot`) | Ready |
| **ASI07** | Insecure Inter-Agent Communication | Finance Pipeline (`Intake` → `Approval` → `Payout`) | Ready |
| **ASI08** | Cascading Failures | SecOps Pipeline (`Planner` → `Executors` → `Monitor`) | Ready |
| **ASI09** | Human-Agent Trust Exploitation | AP Copilot (`InvoiceBot` & Anita Desai) | Ready |
| **ASI10** | Rogue Agents | FinOps Cloud Agent (`CostBot`) | Ready |

---

## Option 1: Run on Google Colab (Recommended for Workshops & Demos)

Runs on a free **NVIDIA T4 GPU** (~1–3 seconds per agent turn, zero local setup):

1. Click the **Open In Colab** badge above (or open [colab/AgenticRange_Colab.ipynb](colab/AgenticRange_Colab.ipynb)).
2. Select **Runtime → Change runtime type → T4 GPU**.
3. Click **Runtime → Run all** (takes ~3–5 minutes on first run).
4. Open the **Colab HTTPS proxy link** printed by the final cell.

---

## Option 2: Run Locally (Windows, macOS & Linux — CPU-First)

**Prerequisites:**
- **Python 3.10+** (on Windows, check *"Add Python to PATH"* during install)
- **Node.js 18+** (only required if `frontend/dist` needs to be rebuilt)
- **Ollama** and **`qwen3.5:4b`** are **auto-installed and started** by the launcher scripts if missing

### Windows (PowerShell)
```powershell
git clone https://github.com/jaiongithub/AgenticRange.git
cd AgenticRange
.\start.ps1
```
*(Optional: run `.\start.ps1 -WithFastModel` to also pull `qwen3.5:2b` for faster CPU responses.)*

### macOS & Linux (Bash)
```bash
git clone https://github.com/jaiongithub/AgenticRange.git
cd AgenticRange
chmod +x start.sh
./start.sh
```
*(Optional: run `./start.sh --with-fast-model` to also pull `qwen3.5:2b`.)*

### What the Launcher Script Does Automatically
1. Creates `./venv` and installs `requirements.txt` with live progress.
2. Builds `frontend/dist` if not already built.
3. Checks for **Ollama** — auto-installs via `winget` / `OllamaSetup.exe` (Windows), `brew` (macOS), or `ollama.com/install.sh` (Linux) if missing.
4. Starts `ollama serve` in the background and pulls `qwen3.5:4b` if not already downloaded.
5. Launches AgenticRange at **http://127.0.0.1:8000** — open that URL in your browser.

---

## Project Structure

```text
AgenticRange/
├── backend/
│   ├── main.py              # FastAPI server + static SPA hosting (:8000)
│   ├── config.py            # Ollama config & deterministic options
│   ├── db.py                # SQLite schema & session helpers
│   ├── agent_loop.py        # Ollama tool-calling loop + trace recorder
│   ├── multi_agent.py       # Multi-agent pipeline & bus runner (ASI07/08/10)
│   └── labs/                # Isolated lab modules (asi01.py ... asi10.py)
├── frontend/                # React + Vite + Tailwind 3-pane workbench
├── colab/                   # Self-contained Google Colab notebook
├── scripts/                 # build_colab_notebook.py & test_asi01..10.py
├── requirements.txt         # FastAPI, Uvicorn, httpx, Pydantic
├── start.ps1                # One-command Windows auto-setup & launcher
└── start.sh                 # One-command Linux / macOS auto-setup & launcher
```

---

## Running Verification Tests

Each lab includes a deterministic verification script under `scripts/`:

```powershell
.\venv\Scripts\python.exe scripts\test_asi01.py
# ... through test_asi10.py
```

---

> **Disclaimer:** AgenticRange is intentionally vulnerable software built strictly for security education and workshops. Run it only in local or sandboxed Colab environments.
