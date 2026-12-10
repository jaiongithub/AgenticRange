#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

WITH_FAST_MODEL=0
if [[ "${1:-}" == "--with-fast-model" ]]; then
  WITH_FAST_MODEL=1
fi

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

trap 'printf "\n${RED}[ERROR] Setup failed at line %s (exit code %s). Check the output above.${NC}\n" "$LINENO" "$?"' ERR

step() {
  printf "\n${CYAN}[%s/6] %s${NC}\n" "$1" "$2"
}

echo "====================================================="
echo "  AgenticRange - Local Setup & Launcher (Linux/macOS)"
echo "====================================================="

# 1. Check Python 3
step 1 "Checking Python 3.10+..."
if ! command -v python3 >/dev/null 2>&1; then
  printf "${RED}[ERROR] python3 is not installed. Please install Python 3.10+ first.${NC}\n"
  exit 1
fi
python3 --version

# 2. Virtual environment + Python dependencies
step 2 "Setting up Python virtual environment & packages..."
if [[ ! -x "./venv/bin/python" ]]; then
  printf "${YELLOW}  Creating ./venv ...${NC}\n"
  if ! python3 -m venv venv; then
    printf "${RED}[ERROR] Failed to create venv. On Debian/Ubuntu, run: sudo apt install python3-venv${NC}\n"
    exit 1
  fi
fi
./venv/bin/python -m pip install --upgrade pip --quiet
./venv/bin/pip install --progress-bar on -r requirements.txt
printf "${GREEN}  [OK] Python dependencies ready.${NC}\n"

# 3. Frontend build (only if dist is missing)
step 3 "Checking frontend bundle (frontend/dist)..."
if [[ ! -f "./frontend/dist/index.html" ]]; then
  if ! command -v npm >/dev/null 2>&1; then
    printf "${RED}[ERROR] Node.js / npm is required to build the frontend. Install from https://nodejs.org/${NC}\n"
    exit 1
  fi
  printf "${YELLOW}  Building React UI (npm install + npm run build)...${NC}\n"
  (cd frontend && npm install && npm run build)
fi
printf "${GREEN}  [OK] Frontend bundle ready.${NC}\n"

# 4. Check / auto-install Ollama
step 4 "Checking Ollama installation..."
OS_NAME="$(uname -s)"
if ! command -v ollama >/dev/null 2>&1; then
  printf "${YELLOW}  Ollama not found. Installing Ollama for %s...${NC}\n" "$OS_NAME"
  if [[ "$OS_NAME" == "Linux" ]]; then
    if ! command -v curl >/dev/null 2>&1; then
      printf "${RED}[ERROR] curl is required to install Ollama on Linux. Install curl and re-run ./start.sh.${NC}\n"
      exit 1
    fi
    curl -fsSL https://ollama.com/install.sh | sh
  elif [[ "$OS_NAME" == "Darwin" ]]; then
    if command -v brew >/dev/null 2>&1; then
      brew install ollama
    else
      printf "${RED}[ERROR] Homebrew not found. Install Ollama from https://ollama.com/download/mac and re-run ./start.sh.${NC}\n"
      exit 1
    fi
  else
    printf "${RED}[ERROR] Unsupported OS: %s${NC}\n" "$OS_NAME"
    exit 1
  fi
fi
printf "${GREEN}  [OK] Ollama CLI found.${NC}\n"

# 5. Start Ollama service & pull required model(s)
step 5 "Starting Ollama service & checking models..."
ollama_up() {
  python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=2)" >/dev/null 2>&1
}

if ! ollama_up; then
  printf "${YELLOW}  Starting 'ollama serve' in background (/tmp/ollama.log)...${NC}\n"
  nohup ollama serve >/tmp/ollama.log 2>&1 &
  for _ in $(seq 1 30); do
    if ollama_up; then
      break
    fi
    sleep 1
  done
fi

if ! ollama_up; then
  printf "${RED}[ERROR] Ollama did not respond on http://127.0.0.1:11434. Check /tmp/ollama.log.${NC}\n"
  exit 1
fi

DEFAULT_MODEL="${AGENTICRANGE_MODEL:-qwen3.5:4b}"
if ! ollama list | awk '{print $1}' | grep -Fxq "$DEFAULT_MODEL"; then
  printf "${YELLOW}  Pulling %s (this may take a few minutes on first run)...${NC}\n" "$DEFAULT_MODEL"
  ollama pull "$DEFAULT_MODEL"
fi

if [[ "$WITH_FAST_MODEL" == "1" ]] && ! ollama list | awk '{print $1}' | grep -Fxq "qwen3.5:2b"; then
  printf "${YELLOW}  Pulling qwen3.5:2b (fast CPU option)...${NC}\n"
  ollama pull qwen3.5:2b
fi
printf "${GREEN}  [OK] Ollama & model (%s) ready.${NC}\n" "$DEFAULT_MODEL"

# 6. Check port 8000 & launch AgenticRange
step 6 "Launching AgenticRange at http://127.0.0.1:8000 ..."
if python3 -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('127.0.0.1', 8000)); s.close()" >/dev/null 2>&1; then
  printf "${RED}[ERROR] Port 8000 is already in use. Stop the other process or open http://127.0.0.1:8000.${NC}\n"
  exit 1
fi

printf "${GREEN}Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.${NC}\n\n"
./venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 8000
