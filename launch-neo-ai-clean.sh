#!/bin/bash
# NEO AI Desktop Launcher (Clean - Suppresses Audio Warnings)
# Ensures Ollama is running and launches the NEO AI interface without audio warnings

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$HOME/neo-ai/venv"
AI_SCRIPT="$SCRIPT_DIR/neo_ai_desktop.py"
SYSTEM_OLLAMA_MODELS="/usr/share/ollama/.ollama/models"

if [ -z "${OLLAMA_MODELS:-}" ] && [ -d "$SYSTEM_OLLAMA_MODELS" ]; then
    export OLLAMA_MODELS="$SYSTEM_OLLAMA_MODELS"
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  N.E.O AI - Desktop Launcher (Clean)  ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"

# Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Creating...${NC}"
    python3 -m venv "$VENV_PATH"
fi

# Activate virtual environment
echo -e "${BLUE}📦 Activating virtual environment...${NC}"
source "$VENV_PATH/bin/activate"

# Install/update dependencies
echo -e "${BLUE}📚 Installing dependencies...${NC}"
pip install -q --upgrade pip
pip install -q -r "$SCRIPT_DIR/requirements_desktop.txt"

# Check Ollama service
echo -e "${BLUE}🔍 Checking Ollama service...${NC}"
if ! pgrep -f "ollama serve" > /dev/null; then
    echo -e "${YELLOW}⚠️  Ollama not running. Starting...${NC}"
    OLLAMA_MODELS="${OLLAMA_MODELS:-$SYSTEM_OLLAMA_MODELS}" ollama serve &
    sleep 3
else
    echo -e "${GREEN}✅ Ollama is already running${NC}"
fi

# Check Ollama connectivity
if timeout 3 bash -c 'echo > /dev/tcp/localhost/11434' 2>/dev/null; then
    echo -e "${GREEN}✅ Ollama API is responding${NC}"
else
    echo -e "${YELLOW}⚠️  Ollama API not responding. Retrying...${NC}"
    sleep 2
fi

# Launch NEO AI GUI with suppressed warnings
echo -e "${BLUE}🚀 Launching N.E.O AI...${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Suppress ALSA, Jack, and HuggingFace Hub warnings
export ALSA_CARD=default
export SDL_AUDIODRIVER=dummy
python3 "$AI_SCRIPT" 2>&1 | grep -v "ALSA\|Jack\|asound\|jack server\|HF_TOKEN\|pulseaudio" || true

echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${GREEN}✨ N.E.O AI closed${NC}"

deactivate 2>/dev/null || true
