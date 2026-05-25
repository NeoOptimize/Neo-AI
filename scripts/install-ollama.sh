#!/bin/bash

# Ollama Automatic Installation Script
# Detects OS and downloads appropriate installer

set -e

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}[Ollama Installer]${NC} Starting Ollama installation..."

# Detect OS and architecture
OS="unknown"
ARCH=$(uname -m)

if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    DOWNLOAD_URL="https://ollama.ai/download/ollama-linux-$(uname -m).tar.gz"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    # macOS universal installer
    DOWNLOAD_URL="https://ollama.ai/download/Ollama-darwin.zip"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    OS="windows"
    DOWNLOAD_URL="https://ollama.ai/download/OllamaSetup.exe"
fi

echo -e "${YELLOW}OS:${NC} $OS"
echo -e "${YELLOW}Architecture:${NC} $ARCH"

case $OS in
    linux)
        echo -e "${BLUE}[Linux]${NC} Installing Ollama..."
        
        # Create ollama user/group if needed
        if ! id -u ollama > /dev/null 2>&1; then
            echo -e "${YELLOW}[Info]${NC} Creating ollama system user..."
            sudo useradd -r -s /bin/false -U -m -d /var/lib/ollama ollama 2>/dev/null || true
        fi
        
        # Download installer
        echo -e "${YELLOW}[Info]${NC} Downloading Ollama..."
        curl -fsSL https://ollama.ai/install.sh | sh
        
        # Start service
        echo -e "${YELLOW}[Info]${NC} Starting Ollama service..."
        sudo systemctl start ollama || ollama serve > /tmp/ollama.log 2>&1 &
        
        echo -e "${GREEN}[OK]${NC} Ollama installed on Linux"
        ;;
    
    macos)
        echo -e "${BLUE}[macOS]${NC} Installing Ollama..."
        
        # Check if Homebrew is available
        if command -v brew &> /dev/null; then
            echo -e "${YELLOW}[Info]${NC} Installing via Homebrew..."
            brew install ollama
        else
            echo -e "${YELLOW}[Info]${NC} Downloading DMG installer..."
            TEMP_DMG="/tmp/Ollama.dmg"
            curl -fsSL "https://ollama.ai/download/Ollama-darwin.zip" -o "$TEMP_DMG"
            
            # Mount and install
            hdiutil attach "$TEMP_DMG"
            cp -r /Volumes/Ollama/Ollama.app /Applications/
            hdiutil detach /Volumes/Ollama
            rm "$TEMP_DMG"
        fi
        
        # Start Ollama (runs as service on macOS)
        echo -e "${YELLOW}[Info]${NC} Starting Ollama..."
        open -a Ollama &
        
        echo -e "${GREEN}[OK]${NC} Ollama installed on macOS"
        ;;
    
    windows)
        echo -e "${BLUE}[Windows]${NC} Installing Ollama..."
        echo -e "${YELLOW}[Info]${NC} Downloading installer (manually run when download completes)..."
        
        TEMP_EXE="/tmp/OllamaSetup.exe"
        curl -fsSL "https://ollama.ai/download/OllamaSetup.exe" -o "$TEMP_EXE"
        
        echo -e "${GREEN}[OK]${NC} Installer downloaded to $TEMP_EXE"
        echo -e "${YELLOW}[Action Required]${NC} Please run the installer manually"
        
        ;;
    
    *)
        echo -e "${RED}[ERROR]${NC} Unsupported OS: $OSTYPE"
        exit 1
        ;;
esac

# Verify installation
echo -e "${YELLOW}[Info]${NC} Verifying Ollama installation..."
sleep 2

if command -v ollama &> /dev/null; then
    OLLAMA_VER=$(ollama --version 2>/dev/null || echo "installed")
    echo -e "${GREEN}[OK]${NC} Ollama is installed: $OLLAMA_VER"
else
    echo -e "${RED}[ERROR]${NC} Ollama installation verification failed"
    echo -e "${YELLOW}[Info]${NC} Try manual installation:"
    echo "  Visit: https://ollama.ai"
    exit 1
fi

echo -e "${GREEN}[OK]${NC} Ollama installation complete!"
