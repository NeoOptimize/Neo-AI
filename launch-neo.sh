#!/bin/bash
# NEO Neo-like AI Assistant Launcher
# Launches the complete Neural Execution Operator system with interactive UI

set -e

PROJECT_DIR="/home/zenthralix/neo-ai"
SOCKET_PATH="$HOME/.neo/neo_ai.sock"
ENV_DIR="$PROJECT_DIR/neo-ai/venv"
DAEMON_PID=""

# Colors
CYAN='\033[1;36m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
RED='\033[1;31m'
NC='\033[0m'

# Function to print colored messages
print_header() {
    echo -e "${CYAN}"
    cat << 'EOF'
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║          ⬡ NEO - Neural Execution Operator                       ║
║              Neo-like AI Assistant Launcher                   ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

print_step() {
    echo -e "${GREEN}→${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${CYAN}ℹ${NC} $1"
}

cleanup() {
    echo -e "\n${YELLOW}Cleaning up...${NC}"
    if [ -n "$DAEMON_PID" ]; then
        kill $DAEMON_PID 2>/dev/null || true
    fi
    exit 0
}

trap cleanup EXIT INT TERM

# Main launcher
main() {
    print_header
    
    # Check Python environment
    print_step "Checking Python environment..."
    if [ ! -d "$ENV_DIR" ]; then
        print_error "Python environment not found at $ENV_DIR"
        exit 1
    fi
    
    # Activate environment
    source "$ENV_DIR/bin/activate"
    print_info "Python environment activated"
    
    # Check if daemon is already running
    print_step "Checking daemon status..."
    if [ -S "$SOCKET_PATH" ]; then
        print_info "Daemon socket exists, checking if process is alive..."
        if ps aux | grep -q "[p]ython neo_ai_daemon.py"; then
            print_info "Daemon already running, reusing existing connection"
        else
            print_info "Stale socket found, removing..."
            rm -f "$SOCKET_PATH"
            
            # Start fresh daemon
            print_step "Starting NEO daemon..."
            cd "$PROJECT_DIR"
            python neo_ai_daemon.py > /tmp/neo_daemon.log 2>&1 &
            DAEMON_PID=$!
            
            sleep 2
            if [ ! -S "$SOCKET_PATH" ]; then
                print_error "Failed to start daemon"
                tail -20 /tmp/neo_daemon.log
                exit 1
            fi
            print_info "Daemon started (PID: $DAEMON_PID)"
        fi
    else
        # Start new daemon
        print_step "Starting NEO daemon..."
        cd "$PROJECT_DIR"
        python neo_ai_daemon.py > /tmp/neo_daemon.log 2>&1 &
        DAEMON_PID=$!
        
        sleep 2
        if [ ! -S "$SOCKET_PATH" ]; then
            print_error "Failed to start daemon"
            tail -20 /tmp/neo_daemon.log
            exit 1
        fi
        print_info "Daemon started (PID: $DAEMON_PID)"
    fi
    
    # Verify Ollama
    print_step "Verifying Ollama service..."
    if curl -s http://localhost:11434/api/tags &>/dev/null; then
        print_info "✓ Ollama is running and accessible"
    else
        print_error "Ollama not responding at http://localhost:11434"
        print_info "Start Ollama with: ollama serve"
        exit 1
    fi
    
    # Display system info
    echo ""
    echo -e "${CYAN}System Status:${NC}"
    echo "  Socket: $SOCKET_PATH"
    echo "  Daemon PID: $DAEMON_PID"
    echo "  Python: $(python --version)"
    echo "  Status: $([ -S "$SOCKET_PATH" ] && echo "Online ✓" || echo "Offline ✗")"
    echo ""
    
    # Launch Neo UI
    print_step "Launching Neo Interactive UI..."
    echo ""
    
    # Run Neo
    cd "$PROJECT_DIR"
    python neo.py --socket "$SOCKET_PATH"
}

# Run main function
main "$@"
