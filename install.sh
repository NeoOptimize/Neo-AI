#!/bin/bash

# NEO AI v3.0 — Automatic Installation Script
# Downloads Ollama, models, and starts Neo AI

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         NEO AI v3.0 — Automated Setup                      ║"
echo "║        Neural Execution Operator Installation              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color
SYSTEM_OLLAMA_MODELS="/usr/share/ollama/.ollama/models"

if [ -z "${OLLAMA_MODELS:-}" ] && [ -d "$SYSTEM_OLLAMA_MODELS" ]; then
    export OLLAMA_MODELS="$SYSTEM_OLLAMA_MODELS"
    echo -e "${BLUE}[INFO]${NC} Using Ollama models: ${YELLOW}$OLLAMA_MODELS${NC}"
fi

# Detect OS
OS="unknown"
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
fi

echo -e "${BLUE}[INFO]${NC} Detected OS: ${YELLOW}$OS${NC}"

# Step 1: Check Python
echo -e "${BLUE}[STEP 1]${NC} Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR]${NC} Python 3 is required but not installed."
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}[OK]${NC} Python ${YELLOW}$PYTHON_VERSION${NC} found"

# Step 2: Check/Install Ollama
echo ""
echo -e "${BLUE}[STEP 2]${NC} Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo -e "${YELLOW}[INFO]${NC} Ollama not found. Installing..."
    bash scripts/install-ollama.sh
else
    OLLAMA_VERSION=$(ollama --version 2>/dev/null || echo "unknown")
    echo -e "${GREEN}[OK]${NC} Ollama is installed: ${YELLOW}$OLLAMA_VERSION${NC}"
fi

# Step 3: Start Ollama
echo ""
echo -e "${BLUE}[STEP 3]${NC} Starting Ollama service..."
if pgrep -f "ollama serve" > /dev/null; then
    echo -e "${GREEN}[OK]${NC} Ollama already running"
else
    echo -e "${YELLOW}[INFO]${NC} Starting Ollama in background..."
    OLLAMA_MODELS="${OLLAMA_MODELS:-$SYSTEM_OLLAMA_MODELS}" ollama serve > /tmp/ollama.log 2>&1 &
    sleep 3
    
    # Verify Ollama started
    if ! pgrep -f "ollama serve" > /dev/null; then
        echo -e "${RED}[ERROR]${NC} Failed to start Ollama"
        cat /tmp/ollama.log
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Ollama started"
fi

# Wait for Ollama to be ready
echo -e "${YELLOW}[INFO]${NC} Waiting for Ollama to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}[OK]${NC} Ollama is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}[ERROR]${NC} Ollama did not become ready"
        exit 1
    fi
    sleep 1
done

# Step 4: Setup Python virtual environment
echo ""
echo -e "${BLUE}[STEP 4]${NC} Setting up Python virtual environment..."
if [ -d "venv" ]; then
    echo -e "${YELLOW}[INFO]${NC} Virtual environment already exists"
else
    echo -e "${YELLOW}[INFO]${NC} Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}[OK]${NC} Virtual environment created"
fi

# Activate venv
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Step 5: Install Python dependencies
echo ""
echo -e "${BLUE}[STEP 5]${NC} Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install --upgrade pip > /dev/null
    pip install -r requirements.txt > /dev/null
    echo -e "${GREEN}[OK]${NC} Dependencies installed"
else
    echo -e "${RED}[ERROR]${NC} requirements.txt not found"
    exit 1
fi

# Step 6: Download models
echo ""
echo -e "${BLUE}[STEP 6]${NC} Setting up default models..."
bash scripts/setup-models.sh

# Step 7: Summary
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    ✅ Setup Complete!                      ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}NEO AI is ready to use!${NC}"
echo ""
echo -e "${YELLOW}To start Neo AI:${NC}"
echo "  cd neo-core"
echo "  python3 neo_server.py"
echo ""
echo -e "${YELLOW}Then open in browser:${NC}"
echo "  http://localhost:8765"
echo ""
echo -e "${YELLOW}Available models:${NC}"
ollama list | tail -n +2 | head -10 | awk '{print "  • " $1}'
echo ""
echo -e "${BLUE}For more information, see README.md${NC}"
