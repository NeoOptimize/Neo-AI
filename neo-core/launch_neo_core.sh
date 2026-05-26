#!/usr/bin/env bash
# ╔══════════════════════════════════════════════════════╗
# ║   ⬡  NEO v3.0 — NEO Revolution Launcher          ║
# ║      Neural Execution Operator                       ║
# ╚══════════════════════════════════════════════════════╝
set -euo pipefail

NEO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIRS=(
  "$HOME/neo-ai/neo-ai/venv"
  "$HOME/neo-ai/venv"
  "$HOME/neo-ai/venv"
  "$NEO_DIR/venv"
)
PORT="${NEO_PORT:-8765}"
PID_FILE="/tmp/neo-revolution.pid"
LOG_FILE="/tmp/neo-revolution.log"
DEFAULT_MODEL="${NEO_DEFAULT_MODEL:-neo-light:latest}"
SYSTEM_OLLAMA_MODELS="/usr/share/ollama/.ollama/models"

# Colors
C0='\033[0m'
CB='\033[1m'
CY='\033[38;5;51m'   # Cyan
CG='\033[38;5;82m'   # Green
CR='\033[38;5;196m'  # Red
CA='\033[38;5;220m'  # Amber

banner() {
  echo -e "${CY}${CB}=== NEO -- Neural Execution Operator v3.0 ===${C0}"
  echo -e "${CY}${CB}=== NEO-Like AI Revolution System      ===${C0}"
}

info()  { echo -e "  ${CY}[NEO]${C0} $*"; }
ok()    { echo -e "  ${CG}[ ✓ ]${C0} $*"; }
warn()  { echo -e "  ${CA}[ ! ]${C0} $*"; }
err()   { echo -e "  ${CR}[ ✗ ]${C0} $*"; }

configure_ollama_models() {
  if [[ -z "${OLLAMA_MODELS:-}" && -d "$SYSTEM_OLLAMA_MODELS" ]]; then
    export OLLAMA_MODELS="$SYSTEM_OLLAMA_MODELS"
    info "Using Ollama models: $OLLAMA_MODELS"
  fi
}

# ── Cleanup on exit ──────────────────────────────────────
cleanup() {
  if [[ -f "$PID_FILE" ]]; then
    local pid
    pid=$(cat "$PID_FILE" 2>/dev/null || echo "")
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      info "Shutting down NEO server (PID $pid)..."
      kill "$pid" 2>/dev/null || true
    fi
    rm -f "$PID_FILE"
  fi
  echo ""
  info "NEO offline. Goodbye."
}
trap cleanup INT TERM EXIT

# ── Find Python venv ─────────────────────────────────────
find_venv() {
  for d in "${VENV_DIRS[@]}"; do
    if [[ -f "$d/bin/python" ]]; then
      echo "$d"
      return 0
    fi
  done
  return 1
}

# ── Check if port is free ─────────────────────────────────
check_port() {
  if ss -tlnp 2>/dev/null | grep -q ":${PORT} "; then
    warn "Port $PORT is in use — killing old instance..."
    fuser -k "${PORT}/tcp" 2>/dev/null || true
    sleep 1
  fi
}

# ── Install dependencies ──────────────────────────────────
install_deps() {
  local python="$1"
  info "Installing Python dependencies..."
  "$python" -m pip install -q --upgrade pip
  "$python" -m pip install -q \
    "fastapi>=0.111.0" \
    "uvicorn[standard]>=0.29.0" \
    "httpx>=0.27.0" \
    "psutil>=5.9.0" \
    "websockets>=12.0" \
    "pydantic>=2.0.0"
  ok "Dependencies installed"
}

# ── Verify deps ────────────────────────────────────────────
check_deps() {
  local python="$1"
  "$python" -c "import fastapi, uvicorn, httpx, psutil, websockets, pydantic" 2>/dev/null
}

# ── Check Ollama ───────────────────────────────────────────
check_ollama() {
  configure_ollama_models
  if curl -sf http://localhost:11434/api/version >/dev/null 2>&1; then
    local ver
    ver=$(curl -sf http://localhost:11434/api/version | python3 -c "import sys,json;print(json.load(sys.stdin).get('version','?'))" 2>/dev/null || echo "?")
    ok "Ollama running (v${ver})"
    if ! curl -sf http://localhost:11434/api/tags | grep -q '"name"'; then
      warn "Ollama is running but returned no local models. Restart it with: OLLAMA_MODELS=$SYSTEM_OLLAMA_MODELS ollama serve"
    fi
    return 0
  else
    warn "Ollama not running — attempting to start..."
    if command -v ollama &>/dev/null; then
      OLLAMA_MODELS="${OLLAMA_MODELS:-$SYSTEM_OLLAMA_MODELS}" ollama serve &>/dev/null &
      sleep 3
      if curl -sf http://localhost:11434/api/version >/dev/null 2>&1; then
        ok "Ollama started"
        return 0
      fi
    fi
    warn "Ollama unavailable — NEO will run in degraded mode (no LLM)"
    return 1
  fi
}

# ── Open browser ───────────────────────────────────────────
open_browser() {
  local url="http://localhost:${PORT}"
  sleep 2.5
  if command -v xdg-open &>/dev/null; then
    xdg-open "$url" &>/dev/null &
  elif command -v google-chrome &>/dev/null; then
    google-chrome "$url" &>/dev/null &
  elif command -v chromium-browser &>/dev/null; then
    chromium-browser "$url" &>/dev/null &
  fi
}

# ════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════
banner

# 1. Find Python
info "Locating Python environment..."
VENV=""
PYTHON=""

if VENV=$(find_venv 2>/dev/null); then
  PYTHON="$VENV/bin/python"
  ok "Using venv: $VENV"
elif command -v python3 &>/dev/null; then
  PYTHON=$(command -v python3)
  warn "No venv found — using system Python: $PYTHON"
else
  err "Python3 not found! Please install Python 3.10+"
  exit 1
fi

# 2. Check/install deps
info "Checking dependencies..."
if ! check_deps "$PYTHON"; then
  install_deps "$PYTHON"
fi
ok "Dependencies OK"

# 3. Check port
info "Checking port $PORT..."
check_port
ok "Port $PORT available"

# 4. Check Ollama
info "Checking Ollama..."
check_ollama || true

# 5. Start FastAPI server
info "Starting NEO server..."
cd "$NEO_DIR"

NEO_PORT="$PORT" \
NEO_DEFAULT_MODEL="$DEFAULT_MODEL" \
"$PYTHON" neo_server.py >> "$LOG_FILE" 2>&1 &

SERVER_PID=$!
echo "$SERVER_PID" > "$PID_FILE"
ok "NEO server started (PID: $SERVER_PID)"

# 6. Wait for server to be ready
info "Waiting for NEO to come online..."
for i in $(seq 1 15); do
  if curl -sf "http://localhost:${PORT}/api/status" >/dev/null 2>&1; then
    ok "NEO is ONLINE!"
    break
  fi
  sleep 0.7
  if [[ $i -eq 15 ]]; then
    err "Server failed to start. Check logs: $LOG_FILE"
    cat "$LOG_FILE" | tail -20
    exit 1
  fi
done

# 7. Print access info
echo ""
echo -e "  Dashboard  →  http://localhost:${PORT}"
echo -e "  API Docs   →  http://localhost:${PORT}/docs"
echo ""
echo -e "  Model: ${DEFAULT_MODEL}"
echo -e "  Logs:  ${LOG_FILE}"
echo ""

# 8. Browser manual launch info (auto-open disabled)
info "Browser auto-open disabled. Open http://localhost:${PORT} in your web browser."

# 9. Keep alive + stream logs
info "Press Ctrl+C to stop NEO\n"
tail -f "$LOG_FILE" 2>/dev/null &
wait "$SERVER_PID"
