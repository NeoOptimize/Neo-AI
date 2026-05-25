#!/bin/bash
# NEO AI Desktop Setup Script
# Configures NEO AI for desktop usage with voice commands

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$HOME/neo-ai/venv"
NEO_DIR="$HOME/.neo"
CONFIG_DIR="$HOME/.config/Continue"
SYSTEMD_DIR="$HOME/.config/systemd/user"
APPS_DIR="$HOME/.local/share/applications"

# ─────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────

clear
echo -e "${CYAN}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║         N.E.O AI - Desktop Setup Wizard                   ║"
echo "║         Voice Command Interface Installation               ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# ─────────────────────────────────────────────────────────────────
# STEP 1: Check Prerequisites
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}[1/6] Checking prerequisites...${NC}"

check_command() {
    if command -v "$1" &> /dev/null; then
        echo -e "${GREEN}✅ $1${NC}"
        return 0
    else
        echo -e "${RED}❌ $1${NC}"
        return 1
    fi
}

echo "Checking required tools..."
MISSING=0

check_command "python3" || MISSING=1
check_command "pip3" || MISSING=1
check_command "ollama" || MISSING=1

if [ $MISSING -eq 1 ]; then
    echo -e "${RED}❌ Some prerequisites are missing. Please install them first.${NC}"
    exit 1
fi

# ─────────────────────────────────────────────────────────────────
# STEP 2: Setup Virtual Environment
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}\n[2/6] Setting up Python virtual environment...${NC}"

if [ ! -d "$VENV_PATH" ]; then
    echo "Creating virtual environment at $VENV_PATH..."
    python3 -m venv "$VENV_PATH"
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment already exists${NC}"
fi

# Activate venv
source "$VENV_PATH/bin/activate"

echo "Installing dependencies..."
pip install -q --upgrade pip setuptools wheel
pip install -q -r "$SCRIPT_DIR/requirements_desktop.txt"
echo -e "${GREEN}✅ Dependencies installed${NC}"

deactivate

# ─────────────────────────────────────────────────────────────────
# STEP 3: Setup Configuration Directories
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}\n[3/6] Setting up configuration directories...${NC}"

mkdir -p "$NEO_DIR"/{logs,cache,memory}
mkdir -p "$CONFIG_DIR"
mkdir -p "$SYSTEMD_DIR"
mkdir -p "$APPS_DIR"

chmod 700 "$NEO_DIR"

echo -e "${GREEN}✅ Config directories created${NC}"

# ─────────────────────────────────────────────────────────────────
# STEP 4: Verify Ollama Integration
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}\n[4/6] Verifying Ollama integration...${NC}"

if pgrep -f "ollama serve" > /dev/null; then
    echo -e "${GREEN}✅ Ollama service is running${NC}"
    
    # Check API
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Ollama API is responding${NC}"
        
        # Check for models
        MODELS=$(curl -s http://localhost:11434/api/tags | grep -o '"name":"[^"]*"' | wc -l)
        echo -e "${GREEN}✅ Found $MODELS Ollama models${NC}"
    else
        echo -e "${YELLOW}⚠️  Ollama API not responding yet${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Ollama service not running${NC}"
    echo "   You can start it with: ollama serve &"
fi

# ─────────────────────────────────────────────────────────────────
# STEP 5: Create Desktop Entry & Launcher
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}\n[5/6] Creating desktop application entry...${NC}"

# Make scripts executable
chmod +x "$SCRIPT_DIR/launch-neo-ai.sh"
chmod +x "$SCRIPT_DIR/neo_ai_desktop.py"
chmod +x "$SCRIPT_DIR/neo_ai_daemon.py"

# Update desktop file with correct paths
cat > "$APPS_DIR/neo-ai.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=NEO AI
Comment=Voice Command AI Interface - Local Ollama Integration
Exec=bash -c 'source $VENV_PATH/bin/activate && python3 $SCRIPT_DIR/neo_ai_desktop.py'
Icon=system-run
Categories=Utility;Development;
Terminal=false
StartupNotify=true
Keywords=AI;Voice;Command;Assistant;NEO;Ollama;
X-Desktop-File-Install-Version=0.26
EOF

chmod 644 "$APPS_DIR/neo-ai.desktop"
echo -e "${GREEN}✅ Desktop entry created${NC}"

# Update systemd service with correct paths
mkdir -p "$SYSTEMD_DIR"
cat > "$SYSTEMD_DIR/neo-ai.service" <<EOF
[Unit]
Description=NEO AI Voice Command Service
After=network.target
Wants=ollama.service

[Service]
Type=simple
Environment="PATH=$VENV_PATH/bin:/usr/local/bin:/usr/bin:/bin"
Environment="PYTHONUNBUFFERED=1"
ExecStart=$VENV_PATH/bin/python3 $SCRIPT_DIR/neo_ai_daemon.py
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

chmod 644 "$SYSTEMD_DIR/neo-ai.service"
echo -e "${GREEN}✅ Systemd service created${NC}"

# ─────────────────────────────────────────────────────────────────
# STEP 6: Summary & Next Steps
# ─────────────────────────────────────────────────────────────────

echo -e "${BLUE}\n[6/6] Setup complete!${NC}"

echo -e "${CYAN}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                  ✨ SETUP SUCCESSFUL ✨                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${GREEN}📍 Installation Summary:${NC}"
echo "   ✅ Virtual Environment: $VENV_PATH"
echo "   ✅ Config Directory: $NEO_DIR"
echo "   ✅ Desktop Launcher: $APPS_DIR/neo-ai.desktop"
echo "   ✅ Systemd Service: $SYSTEMD_DIR/neo-ai.service"

echo -e "${GREEN}🚀 Quick Start Options:${NC}"
echo ""
echo "   1. Launch NEO AI GUI:"
echo "      bash $SCRIPT_DIR/launch-neo-ai.sh"
echo ""
echo "   2. Start as daemon (systemd):"
echo "      systemctl --user start neo-ai"
echo "      systemctl --user enable neo-ai  # Auto-start on login"
echo ""
echo "   3. Launch from Application Menu:"
echo "      Search for 'NEO AI' in your application menu"
echo ""

echo -e "${YELLOW}⚙️  Configuration:${NC}"
echo "   - Local Ollama API: http://localhost:11434"
echo "   - Config File: $CONFIG_DIR/config.json"
echo "   - Daemon Logs: $NEO_DIR/logs/neo_ai_daemon.log"
echo "   - Socket: $NEO_DIR/neo_ai.sock"
echo ""

echo -e "${CYAN}📖 Voice Command Tips:${NC}"
echo "   • Click '🎤 VOICE COMMAND' to start listening"
echo "   • Or type commands in the text input"
echo "   • First response may take 10-30 seconds"
echo "   • Keep Ollama running in background"
echo "   • Check Ollama status: curl http://localhost:11434/api/tags"
echo ""

echo -e "${GREEN}✨ Enjoy your NEO AI assistant!${NC}\n"
