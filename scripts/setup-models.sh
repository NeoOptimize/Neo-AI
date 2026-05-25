#!/bin/bash

# Setup Default Models for Neo AI
# Pulls recommended models for optimal performance

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}[Model Setup]${NC} Configuring default models..."
echo ""

# Check if Ollama is running
echo -e "${YELLOW}[Check]${NC} Verifying Ollama is running..."
for i in {1..10}; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}[OK]${NC} Ollama is responding"
        break
    fi
    if [ $i -eq 10 ]; then
        echo -e "${RED}[ERROR]${NC} Ollama is not responding"
        echo -e "${YELLOW}[Action]${NC} Start Ollama with: ollama serve"
        exit 1
    fi
    sleep 1
done

echo ""
echo -e "${YELLOW}[Info]${NC} Pulling models (this may take several minutes)..."
echo ""

# Function to pull model with progress
pull_model() {
    local model=$1
    local description=$2
    
    echo -e "${BLUE}[Pulling]${NC} $model ($description)..."
    
    if ollama pull "$model" 2>&1 | tail -1; then
        echo -e "${GREEN}[OK]${NC} $model ready"
    else
        echo -e "${RED}[ERROR]${NC} Failed to pull $model"
        return 1
    fi
    echo ""
}

# Pull models with proper sizing info
echo -e "${YELLOW}Models to install:${NC}"
echo "  1. neo:latest         (5.8GB) - Full capability"
echo "  2. neo-light:latest   (892MB) - Fast responses"
echo ""

# Pull neo-light first (smaller, faster)
pull_model "neo-light:latest" "Fast chat model" || true

# Pull neo (full capability)
pull_model "neo:latest" "Full capability model" || true

echo ""
echo -e "${YELLOW}[Optional]${NC} Additional recommended models:"
echo "  • qwen3:0.6b         (490MB) - Ultra-lightweight"
echo "  • llama3:latest      (4.3GB) - Code & reasoning"
echo ""

# List installed models
echo -e "${BLUE}[Summary]${NC} Installed models:"
echo ""
ollama list 2>/dev/null | tail -n +2 || echo "No models found"

echo ""
echo -e "${GREEN}[OK]${NC} Model setup complete!"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "  1. Start Neo AI: cd neo-core && python3 neo_server.py"
echo "  2. Open browser: http://localhost:8765"
echo "  3. Select model from dropdown"
