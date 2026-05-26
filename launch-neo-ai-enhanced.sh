#!/bin/bash
# NEO AI Enhanced Launcher - OpenClaw-like Computer Control
# Version: 2.0 - Full Computer Operation Agent

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    N.E.O AI v2.0                            ║"
echo "║              Enhanced Computer Control Agent                ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color
SYSTEM_OLLAMA_MODELS="/usr/share/ollama/.ollama/models"

if [ -z "${OLLAMA_MODELS:-}" ] && [ -d "$SYSTEM_OLLAMA_MODELS" ]; then
    export OLLAMA_MODELS="$SYSTEM_OLLAMA_MODELS"
fi

# Check if virtual environment exists
if [ ! -d "$HOME/neo-ai/venv" ]; then
    echo -e "${RED}❌ Virtual environment not found!${NC}"
    echo "Run setup first: bash ~/neo-ai/setup-desktop.sh"
    exit 1
fi

# Activate virtual environment
echo -e "${BLUE}🔧 Activating NEO environment...${NC}"
source "$HOME/neo-ai/venv/bin/activate"

# Check if Ollama is running
echo -e "${BLUE}🔍 Checking Ollama service...${NC}"
if ! pgrep -f "ollama serve" > /dev/null; then
    echo -e "${YELLOW}⚠️  Ollama not running. Starting...${NC}"
    OLLAMA_MODELS="${OLLAMA_MODELS:-$SYSTEM_OLLAMA_MODELS}" nohup ollama serve > /dev/null 2>&1 &
    sleep 3
fi

# Check available models
echo -e "${BLUE}📚 Checking available models...${NC}"
MODELS=$(ollama list 2>/dev/null | grep -E "^(neo-light:latest|neo:latest)" | wc -l)
if [ "$MODELS" -eq 0 ]; then
    echo -e "${YELLOW}⚠️  No active Neo models found. Running model setup...${NC}"
    bash "$HOME/neo-ai/scripts/setup-models.sh"
fi

# Start daemon if not running
echo -e "${BLUE}🚀 Starting NEO AI daemon...${NC}"
if ! pgrep -f "neo_ai_daemon.py" > /dev/null; then
    nohup python3 ~/neo-ai/neo_ai_daemon.py > ~/.neo/logs/neo_ai_daemon.log 2>&1 &
    sleep 2
fi

# Verify daemon is running
if [ -S ~/.neo/neo_ai.sock ]; then
    echo -e "${GREEN}✅ Daemon running (socket: ~/.neo/neo_ai.sock)${NC}"
else
    echo -e "${RED}❌ Daemon failed to start${NC}"
    echo "Check logs: cat ~/.neo/logs/neo_ai_daemon.log"
    exit 1
fi

echo ""
echo -e "${GREEN}🎯 NEO AI Computer Control Agent Ready!${NC}"
echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    COMPUTER CONTROL CAPABILITIES            ║"
echo "╠══════════════════════════════════════════════════════════════╣"
echo "║ 🖥️  SYSTEM CONTROL: vol_up, vol_down, vol_mute, screenshot   ║"
echo "║ 🖱️  KEYBOARD: type_text, press_hotkey (ctrl+c, alt+tab)     ║"
echo "║ 🌐 BROWSER: open URLs, search web                           ║"
echo "║ 📁 FILES: read, write, copy, move, delete, list directories ║"
echo "║ 📊 SYSTEM INFO: CPU, memory, disk, network usage           ║"
echo "║ ⚙️  PROCESSES: list running apps, kill processes            ║"
echo "║ 🛠️  SHELL: run any terminal command                         ║"
echo "║ 🔍 SECURITY: nmap scanning, code analysis                   ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${YELLOW}💡 Voice Commands:${NC}"
echo "   • \"Open Firefox and search for Python tutorials\""
echo "   • \"Take a screenshot and save it\""
echo "   • \"Check my system performance\""
echo "   • \"List files in my Downloads folder\""
echo "   • \"Increase volume by 20%\""
echo ""
echo -e "${BLUE}🎤 Click VOICE COMMAND button or use text input${NC}"
echo ""

# Launch the desktop app
cd ~/neo-ai
echo -e "${GREEN}🚀 Launching NEO AI Neo HUD...${NC}"
DISPLAY=:0 ~/neo-ai/venv/bin/python3 neo_ai_desktop.py
