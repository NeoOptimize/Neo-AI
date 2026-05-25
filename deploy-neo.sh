#!/bin/bash

# Neo AI Assistant - Automated Deployment Script
# This script handles complete deployment of the Neo AI extension

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Variables
PROJECT_DIR="/home/zenthralix/neo-ai"
EXTENSION_DIR="$PROJECT_DIR/vscode-extension"
VSIX_FILE="$EXTENSION_DIR/neo.neo-ai-assistant-2.0.0.vsix"
SOCKET_PATH="$HOME/.neo/neo_ai.sock"
ENV_DIR="$PROJECT_DIR/neo-ai/venv"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Neo AI Assistant - Automated Deployment System             ║${NC}"
echo -e "${BLUE}║     Version 2.0.0 Production-Ready                             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo

# Function to print status
status() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
    exit 1
}

warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    echo -e "${BLUE}Stage 1: Checking Prerequisites${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # Check Python
    if ! python3 --version &> /dev/null; then
        error "Python 3 not found. Please install Python 3.12 or later."
    fi
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    status "Python $PYTHON_VERSION found"
    
    # Check Node.js
    if ! node --version &> /dev/null; then
        error "Node.js not found. Please install Node.js 18.19.1 or later."
    fi
    NODE_VERSION=$(node --version 2>&1)
    status "Node.js $NODE_VERSION found"
    
    # Check VS Code
    if ! code --version &> /dev/null; then
        error "VS Code not found. Please install VS Code 1.85.0 or later."
    fi
    VSCODE_VERSION=$(code --version 2>&1 | head -1)
    status "VS Code $VSCODE_VERSION found"
    
    # Check Ollama
    if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
        error "Ollama not running. Please start Ollama service: ollama serve"
    fi
    status "Ollama service is running"
    
    # Verify project structure
    if [ ! -d "$PROJECT_DIR" ]; then
        error "Project directory not found: $PROJECT_DIR"
    fi
    status "Project directory found: $PROJECT_DIR"
    
    # Verify VSIX file exists
    if [ ! -f "$VSIX_FILE" ]; then
        error "Extension VSIX file not found: $VSIX_FILE"
    fi
    status "Extension package found: $VSIX_FILE ($(du -h "$VSIX_FILE" | cut -f1))"
    
    echo
}

# Install VS Code Extension
install_extension() {
    echo -e "${BLUE}Stage 2: Installing VS Code Extension${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    info "Installing extension from: $VSIX_FILE"
    
    if code --install-extension "$VSIX_FILE" 2>&1 | grep -q "Extension installed successfully"; then
        status "VS Code extension installed"
    else
        # Try alternative installation method
        code --install-extension "$VSIX_FILE" || warning "Extension installation may require manual completion"
    fi
    
    # Verify installation
    if code --list-extensions 2>/dev/null | grep -q "neo.neo-ai-assistant"; then
        status "Extension verified in VS Code"
    else
        warning "Extension not yet visible in extensions list (may need VS Code reload)"
    fi
    
    echo
}

# Start Daemon
start_daemon() {
    echo -e "${BLUE}Stage 3: Starting Neo AI Daemon${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # Check if already running
    if [ -S "$SOCKET_PATH" ]; then
        warning "Daemon socket already exists. Stopping existing daemon..."
        pkill -f neo_ai_daemon || true
        sleep 2
    fi
    
    info "Starting daemon from: $PROJECT_DIR"
    
    cd "$PROJECT_DIR"
    
    # Activate virtual environment and start daemon
    if [ -f "$ENV_DIR/bin/activate" ]; then
        # Start daemon in background
        source "$ENV_DIR/bin/activate" 2>/dev/null || true
        python neo_ai_daemon.py > /tmp/neo_daemon.log 2>&1 &
        DAEMON_PID=$!
        
        # Wait for socket to be created
        sleep 3
        
        if [ -S "$SOCKET_PATH" ]; then
            status "Daemon started (PID: $DAEMON_PID)"
            status "Socket created at: $SOCKET_PATH"
        else
            error "Daemon failed to start. Check log: /tmp/neo_daemon.log"
        fi
    else
        error "Python virtual environment not found at: $ENV_DIR"
    fi
    
    echo
}

# Configure Extension Settings
configure_settings() {
    echo -e "${BLUE}Stage 4: Configuring Extension Settings${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    info "Recommended settings for Neo AI extension:"
    echo
    cat << 'EOF'
In VS Code, press Ctrl+, to open Settings and search for "neo", then set:

{
  "neo.enabled": true,
  "neo.socketPath": "/home/zenthralix/.neo/neo_ai.sock",
  "neo.ollamaUrl": "http://localhost:11434/v1",
  "neo.model": "qwen2.5-coder:1.5b-instruct-q4_K_M",
  "neo.voiceTimeout": 10,
  "neo.autoStartDaemon": true,
  "neo.enableVoiceIndicator": true,
  "neo.chatFont": "monospace"
}
EOF
    
    echo
    status "Please configure settings manually in VS Code"
    echo
}

# Verify Installation
verify_installation() {
    echo -e "${BLUE}Stage 5: Verifying Installation${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # Check daemon
    if ps aux | grep -q "[n]eo_ai_daemon"; then
        status "Daemon process is running"
    else
        error "Daemon process not found"
    fi
    
    # Check socket
    if [ -S "$SOCKET_PATH" ]; then
        status "Daemon socket is accessible"
    else
        error "Daemon socket not found at: $SOCKET_PATH"
    fi
    
    # Check Ollama connectivity
    if curl -s http://localhost:11434/api/tags | grep -q "qwen2.5-coder"; then
        status "Ollama model is available"
    else
        warning "Ollama model not found - will be downloaded on first use"
    fi
    
    # Check extension in VS Code
    if code --list-extensions 2>/dev/null | grep -q "neo.neo-ai-assistant"; then
        status "Extension is installed in VS Code"
    else
        warning "Extension may need VS Code reload to appear"
    fi
    
    echo
}

# Print next steps
next_steps() {
    echo -e "${BLUE}Deployment Complete!${NC}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo
    echo -e "${GREEN}Next Steps:${NC}"
    echo "1. Reload VS Code: Press Ctrl+Shift+P, type 'Reload Window'"
    echo "2. Open chat panel: Press Ctrl+Shift+N"
    echo "3. Configure settings: Press Ctrl+, and search for 'neo'"
    echo "4. Test voice input: Press Ctrl+Shift+V"
    echo "5. Try system control: Press Ctrl+Shift+S"
    echo
    echo -e "${BLUE}Keyboard Shortcuts:${NC}"
    echo "  Ctrl+Shift+N : Open NEO Chat Panel"
    echo "  Ctrl+Shift+V : Start Voice Input"
    echo "  Ctrl+Shift+S : System Control Menu"
    echo "  Ctrl+Shift+T : Tool Execution Menu"
    echo
    echo -e "${BLUE}Documentation:${NC}"
    echo "  $PROJECT_DIR/DEPLOYMENT_GUIDE.md"
    echo "  $PROJECT_DIR/VSCODE_SETUP_GUIDE.md"
    echo "  $PROJECT_DIR/OPERATIONS_REFERENCE.md"
    echo
    echo -e "${BLUE}Daemon Management:${NC}"
    echo "  View logs: tail -f /tmp/neo_daemon.log"
    echo "  Stop daemon: pkill -f neo_ai_daemon"
    echo "  Check socket: ls -la $SOCKET_PATH"
    echo
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo
}

# Main execution
main() {
    check_prerequisites
    install_extension
    start_daemon
    configure_settings
    verify_installation
    next_steps
    
    echo -e "${GREEN}✓ Deployment Successful!${NC}"
    echo "  Version 2.0.0 - Production Ready"
    echo "  Neo AI Assistant is ready to use"
    echo
}

# Run main
main "$@"
