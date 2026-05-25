#!/bin/bash
# NEO AI - System Verification & Testing Script

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

VENV_PATH="$HOME/neo-ai/venv"
NEO_DIR="$HOME/.neo"
SCRIPT_DIR="$HOME/neo-ai"

echo -e "${CYAN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║          NEO AI - System Verification Tool                 ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════════╝${NC}\n"

# Track status
PASS=0
FAIL=0

test_component() {
    local name=$1
    local cmd=$2
    local expected=${3:-0}
    
    if eval "$cmd" > /dev/null 2>&1; then
        if [ "$expected" -eq 0 ] || [ $? -eq "$expected" ]; then
            echo -e "${GREEN}✅${NC} $name"
            ((PASS++))
        else
            echo -e "${RED}❌${NC} $name (exit code mismatch)"
            ((FAIL++))
        fi
    else
        echo -e "${RED}❌${NC} $name"
        ((FAIL++))
    fi
}

# ─────────────────────────────────────────────────────────────────
# SECTION 1: Python & Dependencies
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[1] Python Environment${NC}"
test_component "Python 3 installed" "python3 --version"
test_component "Virtual environment exists" "[ -d '$VENV_PATH' ]"
test_component "Virtual environment functional" "source '$VENV_PATH/bin/activate' && python3 --version && deactivate"

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 2: Ollama Integration
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[2] Ollama Integration${NC}"
test_component "Ollama installed" "which ollama"
test_component "Ollama service running" "pgrep -f 'ollama serve' > /dev/null"
test_component "Ollama API responding" "curl -s http://localhost:11434/api/tags | grep -q models"
test_component "Models available" "[ \$(curl -s http://localhost:11434/api/tags | grep -o '\"name\"' | wc -l) -gt 0 ]"

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 3: NEO Files & Configuration
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[3] NEO Installation${NC}"
test_component "NEO directory" "[ -d '$NEO_DIR' ]"
test_component "NEO logs directory" "[ -d '$NEO_DIR/logs' ]"
test_component "NEO memory directory" "[ -d '$NEO_DIR/memory' ]"
test_component "NEO AI desktop file" "[ -f '$HOME/.local/share/applications/neo-ai.desktop' ]"
test_component "Systemd service file" "[ -f '$HOME/.config/systemd/user/neo-ai.service' ]"

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 4: Application Files
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[4] Application Files${NC}"
test_component "NEO AI GUI script" "[ -f '$SCRIPT_DIR/neo_ai_desktop.py' ]"
test_component "NEO AI daemon script" "[ -f '$SCRIPT_DIR/neo_ai_daemon.py' ]"
test_component "NEO AI client script" "[ -f '$SCRIPT_DIR/neo_ai_client.py' ]"
test_component "Launcher script" "[ -f '$SCRIPT_DIR/launch-neo-ai.sh' ]"
test_component "Requirements file" "[ -f '$SCRIPT_DIR/requirements_desktop.txt' ]"

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 5: Python Dependencies
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[5] Python Dependencies${NC}"

source "$VENV_PATH/bin/activate" 2>/dev/null

deps=("customtkinter" "speech_recognition" "requests" "PIL" "openai")
for dep in "${deps[@]}"; do
    python3 -c "import ${dep//-/_}" 2>/dev/null && \
        echo -e "${GREEN}✅${NC} $dep" && ((PASS++)) || \
        echo -e "${YELLOW}⚠️ ${NC} $dep (optional)" && ((FAIL++))
done

deactivate 2>/dev/null

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 6: System Requirements
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[6] System Requirements${NC}"

# Check audio device
if aplay -l > /dev/null 2>&1 || pactl list short sinks > /dev/null 2>&1; then
    echo -e "${GREEN}✅${NC} Audio output"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Audio output (may not work)"
    ((FAIL++))
fi

# Check microphone
if arecord -l > /dev/null 2>&1 || pactl list short sources > /dev/null 2>&1; then
    echo -e "${GREEN}✅${NC} Microphone input"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Microphone input (voice may not work)"
    ((FAIL++))
fi

# Check display
if [ -n "$DISPLAY" ]; then
    echo -e "${GREEN}✅${NC} X11 Display"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} X11 Display (GUI may not work)"
    ((FAIL++))
fi

# Check disk space
DISK_FREE=$(df -BG "$HOME" | tail -1 | awk '{print $4}' | sed 's/G//')
if [ "$DISK_FREE" -gt 1 ]; then
    echo -e "${GREEN}✅${NC} Disk space (${DISK_FREE}GB free)"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Low disk space (${DISK_FREE}GB free)"
    ((FAIL++))
fi

# Check memory
MEM_AVAILABLE=$(free -m | awk '/^Mem:/{print $7}')
if [ "$MEM_AVAILABLE" -gt 512 ]; then
    echo -e "${GREEN}✅${NC} Available memory (${MEM_AVAILABLE}MB)"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Low memory (${MEM_AVAILABLE}MB)"
    ((FAIL++))
fi

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 7: Daemon Status
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[7] Daemon Status${NC}"

DAEMON_STATUS=$(systemctl --user is-active neo-ai 2>/dev/null || echo "inactive")
if [ "$DAEMON_STATUS" = "active" ]; then
    echo -e "${GREEN}✅${NC} Daemon running"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Daemon not running (can be started)"
    ((FAIL++))
fi

if [ -S "$NEO_DIR/neo_ai.sock" ] 2>/dev/null; then
    echo -e "${GREEN}✅${NC} Daemon socket"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️${NC} Daemon socket (daemon may not be running)"
    ((FAIL++))
fi

echo ""

# ─────────────────────────────────────────────────────────────────
# SECTION 8: Quick Functionality Tests
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[8] Functionality Tests${NC}"

# Test Python import
source "$VENV_PATH/bin/activate" 2>/dev/null
python3 -c "from PIL import Image, ImageDraw; print('Pillow OK')" > /dev/null 2>&1 && \
    echo -e "${GREEN}✅${NC} Image processing" && ((PASS++)) || \
    echo -e "${RED}❌${NC} Image processing" && ((FAIL++))

python3 -c "import speech_recognition; print('Speech OK')" > /dev/null 2>&1 && \
    echo -e "${GREEN}✅${NC} Speech recognition" && ((PASS++)) || \
    echo -e "${RED}❌${NC} Speech recognition" && ((FAIL++))

deactivate 2>/dev/null

# Test Ollama models
MODELS=$(curl -s http://localhost:11434/api/tags 2>/dev/null | grep -o '"name":"[^"]*"' | wc -l)
if [ "$MODELS" -gt 0 ]; then
    echo -e "${GREEN}✅${NC} Ollama models ($MODELS found)"
    ((PASS++))
else
    echo -e "${RED}❌${NC} Ollama models"
    ((FAIL++))
fi

echo ""

# ─────────────────────────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────────────────────────

TOTAL=$((PASS + FAIL))

echo -e "${CYAN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                      TEST SUMMARY                         ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════════╝${NC}"

echo ""
echo -e "Total Tests: ${CYAN}$TOTAL${NC}"
echo -e "Passed: ${GREEN}$PASS${NC}"
echo -e "Failed/Warning: ${YELLOW}$FAIL${NC}"

if [ $FAIL -eq 0 ]; then
    echo -e "\n${GREEN}✨ All systems operational!${NC}"
    echo -e "You can now launch NEO AI with:"
    echo -e "${CYAN}bash ~/neo-ai/launch-neo-ai.sh${NC}\n"
elif [ $FAIL -le 3 ]; then
    echo -e "\n${YELLOW}⚠️  Some optional features may not work${NC}"
    echo -e "Most functionality is available. Try launching anyway:"
    echo -e "${CYAN}bash ~/neo-ai/launch-neo-ai.sh${NC}\n"
else
    echo -e "\n${RED}❌ Some critical components are missing${NC}"
    echo -e "Please review the failures above and run:"
    echo -e "${CYAN}bash ~/neo-ai/setup-desktop.sh${NC}\n"
fi

# ─────────────────────────────────────────────────────────────────
# NEXT STEPS
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}Recommended Next Steps:${NC}"
echo "1. Launch GUI: bash ~/neo-ai/launch-neo-ai.sh"
echo "2. Start daemon: systemctl --user start neo-ai"
echo "3. Test CLI: python3 ~/neo-ai/neo_ai_client.py 'hello'"
echo "4. View logs: journalctl --user -u neo-ai -f"
echo "5. Read guide: cat ~/neo-ai/README_NEO.md"
echo ""
