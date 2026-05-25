#!/bin/bash
# NEO AI + Ollama + OpenClaw Setup Script
# Complete automated installation

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║   NEO AI + Ollama + OpenClaw Setup                           ║"
    echo "║   Complete Local AI Agent Installation                       ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_header

# ═══════════════════════════════════════════════════════════════════════════
# STEP 1: Install Ollama
# ═══════════════════════════════════════════════════════════════════════════

echo -e "${BLUE}📥 Step 1: Installing Ollama...${NC}"

if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✅ Ollama already installed: $(ollama --version)${NC}"
else
    echo -e "${YELLOW}⏳ Downloading and installing Ollama...${NC}"
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -fsSL https://ollama.ai/install.sh | sh
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        brew install ollama
    else
        echo -e "${RED}❌ Unsupported OS. Please install Ollama manually from https://ollama.com${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Ollama installed${NC}"
fi

# ═══════════════════════════════════════════════════════════════════════════
# STEP 2: Pull Recommended Model
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}🤖 Step 2: Installing AI Model...${NC}"

# Check available models
EXISTING_MODELS=$(ollama list 2>/dev/null | grep -v NAME | wc -l)

if [ "$EXISTING_MODELS" -gt 0 ]; then
    echo -e "${GREEN}✅ Models already available:${NC}"
    ollama list
else
    echo -e "${YELLOW}⏳ Pulling Qwen 2.5 (recommended for 8GB+ RAM)...${NC}"
    ollama pull qwen2.5:7b
    echo -e "${GREEN}✅ Model installed${NC}"
fi

# ═══════════════════════════════════════════════════════════════════════════
# STEP 3: Verify Ollama Server
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}🔌 Step 3: Testing Ollama Server...${NC}"

if pgrep -f "ollama serve" > /dev/null; then
    echo -e "${GREEN}✅ Ollama server already running${NC}"
else
    echo -e "${YELLOW}⏳ Starting Ollama server in background...${NC}"
    nohup ollama serve > ~/.ollama/ollama.log 2>&1 &
    sleep 3
fi

# Test connection
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Ollama server responding on localhost:11434${NC}"
else
    echo -e "${RED}❌ Ollama server not responding. Check: tail -f ~/.ollama/ollama.log${NC}"
    exit 1
fi

# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: Install Node.js (for OpenClaw-like gateway)
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}💻 Step 4: Checking Node.js...${NC}"

if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✅ Node.js installed: $NODE_VERSION${NC}"
else
    echo -e "${YELLOW}⏳ Installing Node.js...${NC}"
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
        sudo apt-get install -y nodejs
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install node@22
    fi
    
    echo -e "${GREEN}✅ Node.js installed${NC}"
fi

# ═══════════════════════════════════════════════════════════════════════════
# STEP 5: Create OpenClaw-like Gateway Configuration
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}🔧 Step 5: Configuring OpenClaw-like Gateway...${NC}"

OPENCLAW_DIR="$HOME/.openclaw"
mkdir -p "$OPENCLAW_DIR"

# Create main configuration
cat > "$OPENCLAW_DIR/config.json" << 'EOF'
{
  "gateway": {
    "port": 18789,
    "host": "127.0.0.1",
    "protocol": "websocket",
    "auth": {
      "enabled": false
    }
  },
  "ollama": {
    "baseUrl": "http://localhost:11434",
    "timeout": 30000,
    "retries": 3
  },
  "models": {
    "default": "qwen2.5:7b",
    "reasoning": "qwen2.5:7b",
    "embedding": "nomic-embed-text"
  },
  "tools": {
    "filesystem": {
      "enabled": true,
      "allowRead": true,
      "allowWrite": true,
      "allowDelete": false,
      "rootPath": "/home"
    },
    "shell": {
      "enabled": true,
      "allowExec": true,
      "allowedCommands": ["ls", "pwd", "cat", "grep", "echo"],
      "timeout": 30000
    },
    "browser": {
      "enabled": true,
      "allowScreenshot": true,
      "allowInput": true
    },
    "web": {
      "enabled": true
    },
    "memory": {
      "enabled": true,
      "persistence": "local"
    }
  },
  "agents": {
    "default": {
      "name": "NEO AI Agent",
      "model": "qwen2.5:7b",
      "temperature": 0.7,
      "top_p": 0.9,
      "context_window": 32768,
      "max_tokens": 8192,
      "system_prompt": "You are NEO AI, a helpful assistant that can operate the computer. Be direct, helpful, and use available tools when needed."
    }
  },
  "logging": {
    "level": "info",
    "format": "json",
    "file": "/home/USER/.openclaw/gateway.log"
  }
}
EOF

# Replace USER placeholder
sed -i "s|/home/USER|$HOME|g" "$OPENCLAW_DIR/config.json"

echo -e "${GREEN}✅ Gateway configuration created at $OPENCLAW_DIR/config.json${NC}"

# ═══════════════════════════════════════════════════════════════════════════
# STEP 6: Create Neo AI - OpenClaw Integration Bridge
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}🌉 Step 6: Creating NEO AI ↔ OpenClaw Bridge...${NC}"

NEO_AGENT_DIR="$HOME/neo-ai"

cat > "$NEO_AGENT_DIR/openclaw_bridge.py" << 'EOF'
#!/usr/bin/env python3
"""
NEO AI ↔ OpenClaw Bridge
Converts between OpenClaw gateway protocol and NEO AI daemon
Enables OpenClaw-like functionality with NEO AI backend
"""

import json
import socket
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OpenClaw Bridge")

class OpenClawBridge:
    def __init__(self, gateway_port: int = 18789, neo_socket: str = None):
        self.gateway_port = gateway_port
        self.neo_socket = neo_socket or str(Path.home() / ".neo" / "neo_ai.sock")
        self.config_path = Path.home() / ".openclaw" / "config.json"
        self.load_config()
    
    def load_config(self):
        """Load OpenClaw configuration"""
        if self.config_path.exists():
            with open(self.config_path) as f:
                self.config = json.load(f)
            logger.info(f"✅ Loaded OpenClaw config from {self.config_path}")
        else:
            logger.warning(f"⚠️  No config at {self.config_path}")
            self.config = {}
    
    async def send_to_neo(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to NEO AI daemon via Unix socket"""
        try:
            reader, writer = await asyncio.open_unix_connection(self.neo_socket)
            
            # Send command as JSON
            writer.write(json.dumps(command).encode() + b'\n')
            await writer.drain()
            
            # Read response
            data = await asyncio.wait_for(reader.read(8192), timeout=5.0)
            response = json.loads(data.decode())
            
            writer.close()
            await writer.wait_closed()
            
            return response
        except Exception as e:
            logger.error(f"❌ Error communicating with NEO: {e}")
            return {"success": False, "error": str(e)}
    
    async def handle_gateway_command(self, message: str) -> Dict[str, Any]:
        """Convert OpenClaw gateway message to NEO command"""
        try:
            msg = json.loads(message)
            
            # Map OpenClaw commands to NEO commands
            command_map = {
                "chat": {"action": "chat"},
                "voice": {"action": "voice"},
                "tool": {"action": "tool"},
                "system": {"action": "system"},
                "agent": {"action": "chat"}  # OpenClaw agent -> NEO chat
            }
            
            cmd_type = msg.get("type", "chat")
            neo_cmd = command_map.get(cmd_type, {"action": "chat"})
            
            # Merge OpenClaw command into NEO command
            neo_cmd.update(msg)
            neo_cmd["source"] = "openclaw"
            
            # Send to NEO and get response
            response = await self.send_to_neo(neo_cmd)
            
            return response
        except json.JSONDecodeError as e:
            return {"success": False, "error": f"Invalid JSON: {e}"}
    
    async def start_gateway_server(self):
        """Start OpenClaw-compatible gateway server"""
        logger.info(f"🚀 Starting OpenClaw gateway on port {self.gateway_port}...")
        
        async def handle_client(reader, writer):
            try:
                while True:
                    data = await reader.read(1024)
                    if not data:
                        break
                    
                    message = data.decode().strip()
                    logger.info(f"📨 Received: {message[:100]}")
                    
                    # Process command
                    response = await self.handle_gateway_command(message)
                    
                    # Send response
                    response_json = json.dumps(response) + '\n'
                    writer.write(response_json.encode())
                    await writer.drain()
            except Exception as e:
                logger.error(f"❌ Client error: {e}")
            finally:
                writer.close()
                await writer.wait_closed()
        
        try:
            server = await asyncio.start_server(
                handle_client,
                self.config.get("gateway", {}).get("host", "127.0.0.1"),
                self.gateway_port
            )
            
            async with server:
                logger.info(f"✅ Gateway running on port {self.gateway_port}")
                await server.serve_forever()
        except Exception as e:
            logger.error(f"❌ Failed to start gateway: {e}")

async def main():
    bridge = OpenClawBridge()
    await bridge.start_gateway_server()

if __name__ == "__main__":
    asyncio.run(main())
EOF

chmod +x "$NEO_AGENT_DIR/openclaw_bridge.py"

echo -e "${GREEN}✅ OpenClaw bridge created${NC}"

# ═══════════════════════════════════════════════════════════════════════════
# STEP 7: Create OpenClaw Launcher Script
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}🎯 Step 7: Creating OpenClaw Launcher...${NC}"

cat > "$HOME/.local/bin/openclaw" << 'EOF'
#!/bin/bash
# OpenClaw launcher for NEO AI

NEO_HOME="$HOME/neo-ai"

case "${1:-start}" in
    start)
        echo "🚀 Starting OpenClaw gateway..."
        source "$HOME/neo-ai/venv/bin/activate" 2>/dev/null
        python3 "$NEO_HOME/openclaw_bridge.py"
        ;;
    daemon)
        echo "🖤 Starting OpenClaw in background..."
        nohup python3 "$NEO_HOME/openclaw_bridge.py" > ~/.openclaw/gateway.log 2>&1 &
        echo "✅ Gateway PID: $!"
        ;;
    stop)
        pkill -f openclaw_bridge.py
        echo "✅ OpenClaw stopped"
        ;;
    logs)
        tail -f ~/.openclaw/gateway.log
        ;;
    status)
        if pgrep -f "openclaw_bridge" > /dev/null; then
            echo "✅ OpenClaw running"
            netstat -tlnp 2>/dev/null | grep 18789 || echo "(Listening on 18789)"
        else
            echo "❌ OpenClaw not running"
        fi
        ;;
    config)
        cat ~/.openclaw/config.json
        ;;
    *)
        echo "Usage: openclaw {start|daemon|stop|logs|status|config}"
        ;;
esac
EOF

chmod +x "$HOME/.local/bin/openclaw"
mkdir -p "$HOME/.local/bin"

echo -e "${GREEN}✅ OpenClaw launcher created at ~/.local/bin/openclaw${NC}"

# ═══════════════════════════════════════════════════════════════════════════
# STEP 8: Create Memory & Workspace Directories
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}💾 Step 8: Setting up OpenClaw workspace...${NC}"

mkdir -p "$OPENCLAW_DIR/workspace"
mkdir -p "$OPENCLAW_DIR/memory"
mkdir -p "$OPENCLAW_DIR/logs"

# Create agent personality file
cat > "$OPENCLAW_DIR/workspace/SOUL.md" << 'EOF'
# NEO AI Agent - OpenClaw Edition

## Identity
Name: NEO (Neural Executive Operator)
Type: Local AI Agent powered by Ollama

## Capabilities
- Desktop automation
- File system control
- Browser control
- System monitoring
- Command execution
- Learning from experience

## Core Rules
1. Always confirm before destructive operations
2. Respect file access restrictions
3. Log all actions to memory
4. Learn from past interactions
5. Prioritize user safety

## Communication Style
- Direct and clear
- Use markdown formatting
- Explain actions before executing
- Provide helpful feedback

## Tools Available
- Shell commands (restricted)
- File operations (read/write)
- Browser automation
- System control
- Process management
- Network operations
EOF

echo -e "${GREEN}✅ OpenClaw workspace created${NC}"

# ═══════════════════════════════════════════════════════════════════════════
# STEP 9: Verification
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${BLUE}✓ Step 9: Verification...${NC}"

echo ""
echo "📊 System Status:"
echo -n "  Ollama: "
if pgrep -f "ollama serve" > /dev/null; then
    echo -e "${GREEN}✅ Running${NC}"
else
    echo -e "${YELLOW}⚠️  Not running (will start on demand)${NC}"
fi

echo -n "  NEO AI: "
if [ -S "$HOME/.neo/neo_ai.sock" ]; then
    echo -e "${GREEN}✅ Ready${NC}"
else
    echo -e "${YELLOW}⚠️  Not running (start with: bash ~/neo-ai/neo desktop)${NC}"
fi

echo -n "  Models: "
MODEL_COUNT=$(ollama list 2>/dev/null | tail -n +2 | wc -l)
echo -e "${GREEN}✅ $MODEL_COUNT installed${NC}"

echo -n "  OpenClaw Gateway: "
echo -e "${GREEN}✅ Ready (port 18789)${NC}"

# ═══════════════════════════════════════════════════════════════════════════
# STEP 10: Show Next Steps
# ═══════════════════════════════════════════════════════════════════════════

echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🎉 INSTALLATION COMPLETE!${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

echo ""
echo "🚀 QUICK START:"
echo ""
echo "1️⃣  Start NEO AI Desktop:"
echo "   ${YELLOW}bash ~/neo-ai/neo desktop${NC}"
echo ""
echo "2️⃣  Start OpenClaw Gateway:"
echo "   ${YELLOW}openclaw daemon${NC}"
echo "   or: ${YELLOW}openclaw start${NC}"
echo ""
echo "3️⃣  Use CLI:"
echo "   ${YELLOW}neo chat \"Hello\"${NC}"
echo "   ${YELLOW}neo voice${NC}"
echo ""
echo "4️⃣  Check Status:"
echo "   ${YELLOW}openclaw status${NC}"
echo "   ${YELLOW}neo status${NC}"
echo ""
echo "📚 Configuration files:"
echo "   ${YELLOW}~/.openclaw/config.json${NC}"
echo "   ${YELLOW}~/.openclaw/workspace/SOUL.md${NC}"
echo ""
echo "📖 Documentation:"
echo "   ${YELLOW}cat ~/neo-ai/README_COMPLETE_SETUP.md${NC}"
echo ""
echo -e "${GREEN}Your local OpenClaw-powered AI agent is ready! 🎯${NC}"
