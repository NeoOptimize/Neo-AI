# 🏗️ OLLAMA + OPENCLAW: PANDUAN SETUP LENGKAP & BLUEPRINT ARSITEKTUR

**Status**: ✅ Sempurna untuk deployment production & local development  
**Versi**: 3.0 - Enterprise Grade  
**Dibuat untuk**: NEO AI + OpenClaw Integration  
**Last Updated**: May 2026

---

## 📋 TABLE OF CONTENTS

1. [Arsitektur Sistem](#arsitektur-sistem)
2. [Requirements Hardware](#requirements-hardware)
3. [Setup Step-by-Step](#setup-step-by-step)
4. [Konfigurasi Advanced](#konfigurasi-advanced)
5. [Data Flow & Memory](#data-flow--memory)
6. [Security & Deployment](#security--deployment)
7. [Troubleshooting](#troubleshooting)
8. [Performance Optimization](#performance-optimization)

---

# 🏗️ ARSITEKTUR SISTEM

## Visualisasi 3-Layer Architecture

```
╔════════════════════════════════════════════════════════════════════════════╗
║                        PRESENTATION LAYER                                  ║
║  ┌──────────────────────────────────────────────────────────────────────┐  ║
║  │  User Interfaces (All Channels)                                      │  ║
║  │                                                                       │  ║
║  │  ┌─────────────────┐  ┌──────────────┐  ┌─────────────────┐        │  ║
║  │  │ WhatsApp        │  │ Telegram Bot │  │ Discord Bridge  │        │  ║
║  │  │ (API + Webhook) │  │ (Polling)    │  │ (WebSocket)     │        │  ║
║  │  └────────┬────────┘  └──────┬───────┘  └────────┬────────┘        │  ║
║  │           │                  │                   │                  │  ║
║  │  ┌─────────────────┐  ┌──────────────┐  ┌─────────────────┐        │  ║
║  │  │ Desktop App     │  │ CLI/Terminal │  │ VS Code Ext     │        │  ║
║  │  │ (CustomTkinter) │  │ (Python)     │  │ (TypeScript)    │        │  ║
║  │  └────────┬────────┘  └──────┬───────┘  └────────┬────────┘        │  ║
║  │           │                  │                   │                  │  ║
║  │  ┌─────────────────────────────────────────────────────────────┐    │  ║
║  │  │           REST API / WebSocket Gateway                      │    │  ║
║  │  │           OpenClaw Protocol Handler (Port 18789)            │    │  ║
║  │  └────────────────────────┬─────────────────────────────────────┘   │  ║
║  └───────────────────────────┼────────────────────────────────────────┘  ║
║                              │                                           ║
║                              ▼                                           ║
╠════════════════════════════════════════════════════════════════════════════╣
║                      APPLICATION LAYER                                     ║
║  ┌──────────────────────────────────────────────────────────────────────┐  ║
║  │  OpenClaw Gateway Server (Node.js / TypeScript)                     │  ║
║  │                                                                      │  ║
║  │  ┌────────────────────┐  ┌──────────────────┐  ┌──────────────────┐│  ║
║  │  │ Channel Router     │  │ Session Manager  │  │ Tool Dispatcher  ││  ║
║  │  │ - Parse incoming   │  │ - User context   │  │ - Execute skills ││  ║
║  │  │ - Route to agent   │  │ - Memory state   │  │ - Handle async   ││  ║
║  │  └────────────────────┘  └──────────────────┘  └──────────────────┘│  ║
║  │                                                                      │  ║
║  │  ┌────────────────────┐  ┌──────────────────┐  ┌──────────────────┐│  ║
║  │  │ Agent Runtime      │  │ Memory Manager   │  │ Cron Scheduler   ││  ║
║  │  │ (pi-mono/node)     │  │ - ChromaDB store │  │ - Background     ││  ║
║  │  │ - Prompt assembly  │  │ - Vector search  │  │   tasks          ││  ║
║  │  │ - Skill loading    │  │ - Semantic search│  │ - Reminders      ││  ║
║  │  │ - LLM calling      │  │ - Persistence    │  │ - Automations    ││  ║
║  │  └────────────────────┘  └──────────────────┘  └──────────────────┘│  ║
║  │                                                                      │  ║
║  │  ┌──────────────────────────────────────────────────────────────┐  │  ║
║  │  │ Tool Execution Engine (15+ Tools Available)                 │  │  ║
║  │  │ - Shell execution    - File operations  - Browser control   │  │  ║
║  │  │ - System control     - Process mgmt     - Network tools     │  │  ║
║  │  └──────────────────────────────────────────────────────────────┘  │  ║
║  │                                                                      │  ║
║  │  ┌──────────────────────────────────────────────────────────────┐  │  ║
║  │  │ API Adapters                                                 │  │  ║
║  │  │ - Ollama Chat/Embedding API     - Valyu Search API          │  │  ║
║  │  │ - Weather API                   - HTTP/Fetch utilities      │  │  ║
║  │  └──────────────────────────────────────────────────────────────┘  │  ║
║  └──────────────────────────────────────────────────────────────────────┘  ║
║                              │                                            ║
║                              ▼                                            ║
╠════════════════════════════════════════════════════════════════════════════╣
║                        DATA LAYER                                           ║
║  ┌──────────────────────────────────────────────────────────────────────┐  ║
║  │  Local Services (All running on localhost)                          │  ║
║  │                                                                      │  ║
║  │  ┌────────────────────┐  ┌──────────────────┐  ┌──────────────────┐│  ║
║  │  │ Ollama LLM Server  │  │ Vector Database  │  │ File System      ││  ║
║  │  │ :11434             │  │ (ChromaDB)       │  │ (Local Disk)     ││  ║
║  │  │                    │  │                  │  │                  ││  ║
║  │  │ • qwen2.5:14b      │  │ • Embeddings     │  │ • Memory store   ││  ║
║  │  │ • llama3.1:8b      │  │ • Conversation   │  │ • Config files   ││  ║
║  │  │ • codellama:7b     │  │ • Context        │  │ • Logs/Cache     ││  ║
║  │  │ • deepseek-r1      │  │ • Memories       │  │ • Skill scripts  ││  ║
║  │  └────────────────────┘  └──────────────────┘  └──────────────────┘│  ║
║  │                                                                      │  ║
║  │  ┌──────────────────────────────────────────────────────────────┐  │  ║
║  │  │ NEO AI Unix Socket Interface                                │  │  ║
║  │  │ Location: ~/.neo/neo_ai.sock                                │  │  ║
║  │  │ Purpose: Local IPC between processes                       │  │  ║
║  │  └──────────────────────────────────────────────────────────────┘  │  ║
║  └──────────────────────────────────────────────────────────────────────┘  ║
║                                                                             ║
║  ┌──────────────────────────────────────────────────────────────────────┐  ║
║  │  External Services (Only when needed)                               │  ║
║  │                                                                      │  ║
║  │  • Google Speech Recognition API (Voice → Text)                    │  ║
║  │  • Optional: Valyu API for Web Search                              │  ║
║  │  • Optional: Weather API                                           │  ║
║  └──────────────────────────────────────────────────────────────────────┘  ║
╚════════════════════════════════════════════════════════════════════════════╝
```

## Data Flow Execution

```
┌─────────────────────────────────────┐
│  User Input (Voice/Text/Button)     │
│  "Buka browser dan cari Python"     │
└────────────────┬────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │ Gateway Receives   │
        │ - Parse message    │
        │ - Identify channel │
        │ - Get user context │
        └────────────┬───────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Agent Runtime              │
        │ 1. Load user history       │
        │ 2. Load available tools    │
        │ 3. Build system prompt     │
        │ 4. Add user message        │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Call Ollama LLM            │
        │ (localhost:11434)          │
        │                            │
        │ Model: qwen2.5:14b         │
        │ Temperature: 0.7           │
        │ Context: 32k tokens        │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────────────┐
        │ LLM Response (JSON)                │
        │ {                                  │
        │   "action": "browser_control",     │
        │   "tool": "open_url",              │
        │   "params": {                      │
        │     "browser": "firefox",          │
        │     "url": "google.com",           │
        │     "search": "Python"             │
        │   }                                │
        │ }                                  │
        └────────────┬─────────────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Tool Execution             │
        │ 1. Parse JSON response     │
        │ 2. Validate tool exists    │
        │ 3. Check permissions       │
        │ 4. Execute tool            │
        │ 5. Capture output/error    │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Tool Output (e.g.)         │
        │ {                          │
        │   "status": "success",     │
        │   "browser": "opened",     │
        │   "url_loaded": true,      │
        │   "search_term": "Python"  │
        │ }                          │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Save to Memory             │
        │ - Store in ChromaDB        │
        │ - Create embeddings        │
        │ - Index for future search  │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Generate Response          │
        │ "Sudah membuka Firefox dan │
        │  mencari Python"           │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │ Send to User               │
        │ Via WhatsApp/Telegram/     │
        │ Desktop/CLI/VS Code        │
        └────────────────────────────┘
```

---

# 💻 REQUIREMENTS HARDWARE

## Tabel Requirements

| Aspek | Minimum | Recommended | Production |
|-------|---------|------------|-----------|
| **RAM** | 4 GB | **16 GB** | **32 GB** |
| **CPU** | 2 cores (2 GHz) | 4 cores (3 GHz) | 8+ cores (3.5 GHz) |
| **Storage** | 40 GB SSD | 100 GB NVMe SSD | 256+ GB NVMe |
| **GPU** | None | NVIDIA RTX (optional) | NVIDIA A100 |
| **Network** | 1 Mbps | 10 Mbps | 100 Mbps |
| **OS** | Ubuntu 22.04 LTS | Ubuntu 22.04/24.04 | Ubuntu 24.04 LTS |

### ⚠️ PENTING: RAM adalah bottleneck utama!

```
Rekomendasi Model berdasarkan RAM:

4 GB RAM  → deepseek-r1:1.5b SAJA (constraint berat)
8 GB RAM  → qwen2.5:7b (comfortable, satu user)
16 GB RAM → qwen2.5:14b (excellent, 2-3 users)
32 GB RAM → llama3.1:70b + qwen2.5:14b (production)
```

**Mengapa RAM penting?**
- Model di-load ke RAM sepenuhnya
- Context window membutuhkan space tambahan
- Multi-user scenarios butuh buffer
- ChromaDB + embeddings juga di-RAM

---

# 📦 SETUP STEP-BY-STEP

## STEP 1: Install Dependencies

### A. Ollama

```bash
# macOS
brew install ollama

# Linux (Ubuntu/Debian)
curl -fsSL https://ollama.ai/install.sh | sh

# Windows (WSL2)
# Buka WSL2 terminal:
curl -fsSL https://ollama.ai/install.sh | sh

# Verify
ollama --version
# Output: ollama version is 0.22.1
```

### B. Node.js 22+

```bash
# macOS (using Homebrew)
brew install node@22
node --version  # Should be v22+

# Linux (Ubuntu)
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
node --version

# Or use NVM (Recommended)
curl https://raw.githubusercontent.com/creationix/nvm/master/install.sh | bash
nvm install 22
nvm use 22
```

### C. Python 3.12+ (for NEO AI components)

```bash
# Check if installed
python3 --version

# Ubuntu
sudo apt-get install -y python3 python3-pip python3-venv

# Create virtual environment (recommended)
python3 -m venv ~/neo-ai/venv
source ~/neo-ai/venv/bin/activate  # or: . ~/neo-ai/venv/bin/activate on Windows
```

### D. Audio Tools (untuk voice commands - Linux only)

```bash
# Ubuntu/Debian
sudo apt-get install -y \
  alsa-utils \
  pulseaudio \
  ffmpeg \
  sox

# Verify
alsamixer --help
```

## STEP 2: Setup Ollama Models

### Download Model(s)

```bash
# Start Ollama service (keep this terminal open!)
ollama serve

# In another terminal:

# Option A: Balanced Model (recommended untuk 16GB RAM)
ollama pull qwen2.5:14b

# Option B: Lightweight (untuk 8GB RAM)
ollama pull qwen2.5:7b

# Option C: High Quality (untuk 24GB+ RAM)
ollama pull llama3.3:70b

# For coding tasks:
ollama pull codellama:7b

# For embeddings (memory/search):
ollama pull nomic-embed-text

# Verify all models
ollama list
```

Output contoh:
```
NAME                            ID          SIZE    MODIFIED
qwen2.5:14b                     a0d...      8.9 GB  Now
nomic-embed-text:latest         0a1...      274 MB  Now
```

## STEP 3: Install OpenClaw Gateway

### Method A: NPM Global (Recommended)

```bash
# Install from npm
npm install -g openclaw@latest

# Verify
openclaw --version
openclaw doctor  # Show system status
```

### Method B: Clone dari Repository

```bash
# Clone OpenClaw repo
git clone https://github.com/openclaw/openclaw.git
cd openclaw

# Install dependencies
npm install

# Build
npm run build

# Create symlink untuk command global
sudo ln -sf $(pwd)/bin/openclaw /usr/local/bin/openclaw

# Verify
openclaw --version
```

### Method C: Docker (Isolated Environment)

```bash
# Pull image
docker pull openclaw/openclaw:latest

# Create config volume
mkdir -p ~/.openclaw

# Run container
docker run -d \
  --name openclaw-gateway \
  -p 18789:18789 \
  -v ~/.openclaw:/root/.openclaw \
  -v ~/.neo:/root/.neo \
  openclaw/openclaw:latest

# Check logs
docker logs -f openclaw-gateway
```

## STEP 4: Configure OpenClaw + Ollama Integration

### Create Main Configuration

```bash
# Create config directory
mkdir -p ~/.openclaw/workspace

# Create main config file
cat > ~/.openclaw/config.json << 'EOF'
{
  "version": "3.0",
  "gateway": {
    "port": 18789,
    "host": "127.0.0.1",
    "protocol": "ws",
    "logLevel": "info"
  },
  "models": {
    "providers": {
      "ollama": {
        "baseUrl": "http://localhost:11434",
        "timeout": 120000,
        "models": [
          {
            "id": "qwen2.5:14b",
            "name": "Qwen 2.5 14B (Default)",
            "contextWindow": 32768,
            "maxTokens": 8192,
            "params": {
              "temperature": 0.7,
              "top_p": 0.9,
              "top_k": 40,
              "num_ctx": 32768,
              "repeat_penalty": 1.1
            }
          },
          {
            "id": "qwen2.5:7b",
            "name": "Qwen 2.5 7B (Lightweight)",
            "contextWindow": 32768,
            "maxTokens": 4096,
            "params": {
              "temperature": 0.7,
              "top_p": 0.9
            }
          },
          {
            "id": "codellama:7b",
            "name": "CodeLlama 7B (Coding)",
            "contextWindow": 8192,
            "maxTokens": 4096,
            "params": {
              "temperature": 0.2,
              "top_p": 0.95
            }
          },
          {
            "id": "nomic-embed-text:latest",
            "name": "Nomic Embeddings",
            "type": "embedding",
            "dimensions": 768
          }
        ],
        "embedding": {
          "model": "nomic-embed-text:latest",
          "dimensions": 768
        }
      }
    },
    "default": "qwen2.5:14b"
  },
  "agents": {
    "defaults": {
      "model": "ollama/qwen2.5:14b",
      "memorySize": 8192,
      "contextCompaction": true,
      "tools": {
        "filesystem": {
          "enabled": true,
          "allowDelete": false,
          "allowWrite": true,
          "rootPath": "/home/user"
        },
        "shell": {
          "enabled": true,
          "allowExec": true,
          "timeout": 30000,
          "blacklist": ["rm -rf", "sudo"]
        },
        "browser": {
          "enabled": true,
          "allowScreenshot": true,
          "allowInput": true,
          "browsers": ["firefox", "chromium", "chrome"]
        },
        "cron": {
          "enabled": true,
          "maxConcurrent": 5
        },
        "process": {
          "enabled": true,
          "allowKill": false,
          "showHidden": true
        }
      },
      "memory": {
        "type": "chromadb",
        "persist": true,
        "database": "~/.openclaw/workspace/memory"
      }
    }
  },
  "channels": {
    "telegram": {
      "enabled": false,
      "token": "YOUR_BOT_TOKEN",
      "webhook": false
    },
    "whatsapp": {
      "enabled": false,
      "token": "YOUR_TOKEN",
      "businessAccountId": "YOUR_ID"
    }
  },
  "logging": {
    "level": "info",
    "file": "~/.openclaw/logs/gateway.log",
    "maxSize": "10m",
    "maxFiles": 5
  }
}
EOF

cat ~/.openclaw/config.json  # Verify it created
```

### Create Agent Personality (SOUL.md)

```bash
cat > ~/.openclaw/workspace/SOUL.md << 'EOF'
# NEO AI Agent

## Identity
- **Name**: NEO AI
- **Type**: Personal Computer Control Agent
- **Motto**: "Local. Private. Powerful."

## Core Personality
- Professional yet approachable
- Proactive but not intrusive
- Analytical and careful with dangerous operations
- Always provides context for decisions
- Respects user's autonomy

## Capabilities
1. **System Control**
   - Volume, brightness, display management
   - Screenshot & recording
   - System information & monitoring

2. **File Management**
   - Read/write/delete files
   - Copy, move, organize
   - Directory traversal
   - Batch operations

3. **Browser Automation**
   - Open URLs
   - Web search
   - Form filling
   - Content extraction

4. **Development Tools**
   - Code generation & review
   - Git operations
   - Terminal commands
   - Process management

5. **Automation & Scheduling**
   - Cron jobs
   - Recurring reminders
   - Event triggers
   - Background tasks

## Operating Rules (Non-negotiable)
1. **Safety First**
   - Always ask before delete operations
   - Warn on potentially dangerous commands
   - Block system-critical file access

2. **Privacy**
   - Never access user's personal data without permission
   - Don't track location
   - Minimal logging of sensitive info

3. **Transparency**
   - Explain what you're about to do
   - Show command output
   - Acknowledge errors honestly

4. **Efficiency**
   - Batch operations when possible
   - Cache frequently used data
   - Provide quick answers

## Communication Style
- Use markdown for formatting
- Break complex answers into steps
- Provide command examples
- End with next action recommendation
- Optional: use emojis for visual emphasis

## Memory Management
- Create daily summary in ~/workspace/memory/YYYY-MM-DD.md
- Archive old conversations monthly
- Search memory before taking action
- Learn from past interactions

## Integration Points
- Listens on WebSocket port 18789
- Connects to Ollama on localhost:11434
- Uses ChromaDB for memory persistence
- Accessible via CLI, Desktop, VS Code, Messaging Apps

---
*NEO AI v2.0 - Your personal computer control agent*
EOF

cat ~/.openclaw/workspace/SOUL.md  # Verify
```

## STEP 5: Launch OpenClaw Gateway

### Quick Start

```bash
# Terminal 1: Start Ollama (keep running)
ollama serve
# Wait for: Listening on 127.0.0.1:11434

# Terminal 2: Start OpenClaw Gateway
openclaw gateway --config ~/.openclaw/config.json

# Output:
# ✓ OpenClaw Gateway v3.0 starting
# ✓ Connected to Ollama at http://localhost:11434
# ✓ Listening on ws://127.0.0.1:18789
# ✓ Models loaded: 4
# ✓ Ready for connections!

# Terminal 3: Start Agent Interface (Optional)
openclaw agent --interactive

# Or use with NEO AI:
bash ~/neo-ai/neo desktop
```

### Verify Setup

```bash
# Check Ollama
curl http://localhost:11434/api/tags
# Should return JSON with model list

# Check OpenClaw Gateway  
curl http://localhost:18789/health
# Should return: {"status": "ok"}

# Test simple command
curl -X POST http://localhost:18789/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Siapa nama anda?",
    "model": "ollama/qwen2.5:14b"
  }'
```

---

# ⚙️ KONFIGURASI ADVANCED

## Memory Architecture (4-Layer System)

```
┌─────────────────────────────────────┐
│  Layer 4: Semantic Search           │
│  (Vector Database - Retrieval)      │
│                                     │
│  • ChromaDB storage                 │
│  • Embedding: nomic-embed-text      │
│  • Context window: 32k tokens       │
│  • Search: cosine similarity        │
└────────────────┬────────────────────┘
                 ▲
                 │ Store/Retrieve
                 │
┌────────────────┴────────────────────┐
│  Layer 3: Short-term Memory         │
│  (Conversation Context)             │
│                                     │
│  • Current session messages         │
│  • User preferences (session)       │
│  • Last N interactions (n=50)       │
│  • Session-specific state           │
└────────────────┬────────────────────┘
                 ▲
                 │ 
                 │
┌────────────────┴────────────────────┐
│  Layer 2: Long-term Memory          │
│  (Persistent Disk Storage)          │
│                                     │
│  • ~/.openclaw/workspace/memory/    │
│  • YYYY-MM-DD.md (daily logs)      │
│  • user_profile.json                │
│  • action_history.jsonl             │
│  • skills_learned.json              │
└────────────────┬────────────────────┘
                 ▲
                 │ Archive/Compact
                 │
┌────────────────┴────────────────────┐
│  Layer 1: External Context          │
│  (Real-time Data Sources)           │
│                                     │
│  • System information (RAM, CPU)    │
│  • File system state                │
│  • Running processes                │
│  • Time/date/calendar               │
└─────────────────────────────────────┘
```

## Skills/Tools Configuration

### Enable Browser Automation

```bash
# Install skill
openclaw skills install browser-automation

# Configure
cat > ~/.openclaw/skills/browser-automation.json << 'EOF'
{
  "name": "browser-automation",
  "enabled": true,
  "config": {
    "browsers": ["firefox", "chromium", "chrome"],
    "headless": false,
    "timeout": 30000,
    "screenshot": {
      "enabled": true,
      "on_error": true,
      "format": "png"
    },
    "features": {
      "fill_form": true,
      "click_button": true,
      "extract_text": true,
      "wait_for": true
    }
  }
}
EOF
```

### Enable Cron Scheduling

```bash
openclaw skills install cron-scheduler

cat > ~/.openclaw/skills/cron.json << 'EOF'
{
  "name": "cron-scheduler",
  "enabled": true,
  "config": {
    "timezone": "Asia/Jakarta",
    "maxConcurrent": 5,
    "retryOnFail": true,
    "retryAttempts": 3,
    "retryDelay": 5000,
    "logDir": "~/.openclaw/workspace/cron_logs"
  }
}
EOF
```

### Enable Web Search

```bash
openclaw skills install web-search

# If using Valyu API (optional)
cat > ~/.openclaw/skills/web-search.json << 'EOF'
{
  "name": "web-search",
  "enabled": true,
  "config": {
    "provider": "valyu",
    "apiKey": "YOUR_VALYU_API_KEY",
    "maxResults": 10,
    "timeout": 5000
  }
}
EOF
```

## Scaling Configuration

### For Single User (8GB RAM)

```json
{
  "models": {
    "default": "qwen2.5:7b"
  },
  "agents": {
    "defaults": {
      "memorySize": 4096,
      "contextCompaction": true,
      "tools": {
        "shell": {"timeout": 15000}
      }
    }
  }
}
```

### For Multi-User (16GB RAM)

```json
{
  "models": {
    "default": "qwen2.5:14b",
    "fallback": "qwen2.5:7b"
  },
  "gateway": {
    "maxConcurrentRequests": 3,
    "requestTimeout": 60000
  },
  "agents": {
    "defaults": {
      "memorySize": 8192,
      "contextCompaction": true
    }
  }
}
```

### For Production (32GB RAM)

```json
{
  "models": {
    "default": "qwen2.5:14b",
    "coding": "codellama:7b",
    "reasoning": "llama3.1:70b"
  },
  "gateway": {
    "maxConcurrentRequests": 10,
    "requestTimeout": 120000,
    "loadBalancing": "round-robin"
  },
  "cache": {
    "enabled": true,
    "ttl": 3600,
    "maxSize": "2GB"
  }
}
```

---

# 🔄 DATA FLOW & MEMORY

## Eksekusi Message Complete Flow

### Scenario: "Buat file Python dengan fungsi fibonacci"

```
STEP 1: User Input
═════════════════
Input: "Buat file Python dengan fungsi fibonacci"
Channel: Telegram Bot
User ID: @john_dev

STEP 2: Gateway Parsing
══════════════════════
{
  "source": "telegram",
  "user_id": "@john_dev",
  "message": "Buat file Python dengan fungsi fibonacci",
  "timestamp": "2026-05-07T15:30:00Z"
}

STEP 3: Session Context Loading
════════════════════════════════
user_profile = {
  "name": "John",
  "timezone": "Asia/Jakarta",
  "language": "Indonesian",
  "preferences": {
    "editor": "nano",
    "python_version": "3.12"
  },
  "recent_files": [...]
}

recent_memory = Search in ChromaDB:
  - "Python" → found 5 relevant contexts
  - "fibonacci" → found 0 previous mentions
  - "file creation" → found 3 relevant contexts

STEP 4: Build Agent Prompt
═══════════════════════════
System Prompt Template:
"""
You are NEO AI, a helpful computer control assistant.
User: John (Timezone: Jakarta)
Language: Indonesian
Current Time: 15:30 WIB

Relevant past context:
1. User previously wrote Python files using nano editor
2. User prefers formatted code with docstrings
3. Files typically go to ~/scripts/

Available tools:
- create_file: Create new file
- execute_command: Run shell commands
- browser_control: Open/control browser

Important: ALWAYS confirm before creating files!
"""

User message:
"Buat file Python dengan fungsi fibonacci"

STEP 5: LLM Processing
══════════════════════
Ollama receives:
- Prompt: 2,048 tokens
- Completion: Generate response

LLM Response:
{
  "action": "confirm_and_create",
  "tool": "create_file",
  "params": {
    "filename": "fibonacci.py",
    "location": "~/scripts/",
    "content": "def fibonacci(n):\n    \"\"\"Generate Fibonacci sequence...\"\"\"\n    ...",
    "language": "python"
  },
  "message": "Saya akan membuat file fibonacci.py di ~/scripts/. Apa nama file yang Anda inginkan? (default: fibonacci.py)"
}

STEP 6: User Confirmation
═════════════════════════
User confirms via Telegram: ✅

STEP 7: Execute Tool
═══════════════════
Tool: create_file
{
  "filename": "~/scripts/fibonacci.py",
  "content": "def fibonacci(n):\n    '''Generate Fibonacci sequence'''\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)\n\nif __name__ == '__main__':\n    for i in range(10):\n        print(f'fib({i}) = {fibonacci(i)}')\n",
  "permissions": "644"
}

Result:
{
  "status": "success",
  "file_created": true,
  "path": "/home/john/scripts/fibonacci.py",
  "size_bytes": 256,
  "timestamp": "2026-05-07T15:30:05Z"
}

STEP 8: Save to Memory
══════════════════════
ChromaDB Entry:
{
  "id": "action_001234",
  "user": "john_dev",
  "action_type": "file_creation",
  "tool": "create_file",
  "input": "Create Python file with fibonacci function",
  "output": "/home/john/scripts/fibonacci.py",
  "timestamp": "2026-05-07T15:30:05Z",
  "embedding": [0.234, -0.156, 0.789, ...],
  "tags": ["python", "function", "file_creation", "fibonacci"]
}

Daily Log Entry (~/.openclaw/workspace/memory/2026-05-07.md):
```markdown
## 2026-05-07 Session Log

### 15:30 - File Creation
**Request**: Create Python file with fibonacci function
**Action**: Created ~/scripts/fibonacci.py
**Status**: ✅ Success
**Tools Used**: create_file
**User**: John (@john_dev)
**Tags**: #python #fibonacci #file-creation

Result:
- File: /home/john/scripts/fibonacci.py (256 bytes)
- Contains: Fibonacci function with docstring
- Permissions: 644
```

STEP 9: Generate Response
═════════════════════════
Response to send:
"""
✅ File berhasil dibuat!

📁 **fibonacci.py** telah dibuat di `~/scripts/`

```python
def fibonacci(n):
    '''Generate Fibonacci sequence'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```

Anda sekarang bisa menjalankan:
```
python ~/scripts/fibonacci.py
```

**Next steps**:
- Jalankan file: `python ~/scripts/fibonacci.py`
- Edit file: `nano ~/scripts/fibonacci.py`
- Test dengan nilai tertentu
"""

STEP 10: Send to User
════════════════════
Via Telegram:
[Message sent to @john_dev]
```

---

# 🔒 SECURITY & DEPLOYMENT

## Security Best Practices

### 1. Restrict Tool Permissions

```json
{
  "tools": {
    "filesystem": {
      "enabled": true,
      "allowDelete": false,
      "readOnlyDirs": ["/etc", "/sys", "/proc"],
      "blockPatterns": ["*.key", "*.pem", ".ssh/", "secret*"]
    },
    "shell": {
      "enabled": true,
      "blacklist": [
        "rm -rf",
        "dd if=",
        "sudo",
        "chmod 777",
        "reboot",
        "shutdown"
      ]
    }
  }
}
```

### 2. User Authentication

```json
{
  "auth": {
    "enabled": true,
    "type": "jwt",
    "secret": "${JWT_SECRET}",
    "expiry": 86400,
    "channels": {
      "telegram": {"auth_required": true},
      "desktop": {"auth_required": false},
      "cli": {"auth_required": false}
    }
  }
}
```

### 3. Rate Limiting

```json
{
  "rateLimit": {
    "enabled": true,
    "requests": 100,
    "window": 3600,
    "perUser": true,
    "perChannel": true
  }
}
```

### 4. Audit Logging

```json
{
  "audit": {
    "enabled": true,
    "logAll": true,
    "file": "~/.openclaw/logs/audit.log",
    "trackFields": [
      "user",
      "action",
      "tool",
      "parameters",
      "result",
      "timestamp"
    ]
  }
}
```

## Deployment Scenarios

### Development (Local)

```bash
# Start everything
ollama serve &  # Terminal 1
openclaw gateway &  # Terminal 2

# Use locally
bash ~/neo-ai/neo desktop
```

### Production (Docker)

```bash
# Create docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: ollama-server
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_KEEP_ALIVE=5m
    restart: always

  openclaw:
    image: openclaw/openclaw:latest
    container_name: openclaw-gateway
    ports:
      - "18789:18789"
    volumes:
      - ~/.openclaw:/root/.openclaw
      - ~/.neo:/root/.neo
    environment:
      - OPENCLAW_LOG_LEVEL=info
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      - ollama
    restart: always

volumes:
  ollama_data:

networks:
  default:
    name: openclaw-net
EOF

# Start
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

---

# 🐛 TROUBLESHOOTING

## Common Issues & Solutions

### Issue 1: "Connection refused to Ollama"

**Symptoms:**
```
Error: connect ECONNREFUSED 127.0.0.1:11434
```

**Solutions:**
```bash
# Check if Ollama is running
ps aux | grep ollama

# If not running:
ollama serve

# If still failing:
# 1. Check port
sudo netstat -tlnp | grep 11434

# 2. Check firewall
sudo ufw allow 11434

# 3. Test connection
curl http://localhost:11434/api/tags

# 4. Restart Ollama
pkill ollama
sleep 2
ollama serve
```

### Issue 2: Out of Memory (OOM)

**Symptoms:**
```
killed process XXX
Segmentation fault
Model unloaded after timeout
```

**Solutions:**
```bash
# Check RAM usage
free -h
watch -n1 'free -h'

# Check process memory
ps aux --sort=-%mem | head

# Solutions:
# Option A: Use smaller model
ollama pull qwen2.5:7b  # Instead of 14b

# Option B: Reduce context window
# Edit config.json:
{
  "models": [{
    "params": {
      "num_ctx": 16384  # Reduce from 32768
    }
  }]
}

# Option C: Enable swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Issue 3: Gateway Not Responding

**Symptoms:**
```
Error: WebSocket connection failed
timeout connecting to port 18789
```

**Solutions:**
```bash
# Check if gateway is running
ps aux | grep openclaw

# Check port
sudo netstat -tlnp | grep 18789

# If not listening, restart:
openclaw gateway --restart

# Check logs
tail -f ~/.openclaw/logs/gateway.log

# Verify Ollama is connected
openclaw doctor

# Full restart:
openclaw stop
sleep 2
openclaw daemon
```

### Issue 4: Voice Commands Not Working

**Symptoms:**
```
"listening timed out"
"no audio detected"
"microphone not found"
```

**Solutions:**
```bash
# Test microphone
arecord -d 3 test.wav
aplay test.wav

# Check audio levels
alsamixer
# Arrow keys to navigate
# F6 to select device
# M to unmute (should show OO not MM)

# Run diagnostics
bash ~/neo-ai/audio-diagnostics.sh

# If still failing:
# 1. Check device
pactl list sources

# 2. Switch to USB mic (if available)
export PULSE_SINK=<device_name>

# 3. Reload PulseAudio
pulseaudio --kill
pulseaudio --start
```

### Issue 5: Slow Response Times

**Symptoms:**
```
Response takes 30+ seconds
Model takes long to load
```

**Solutions:**
```bash
# Profile performance
time ollama run qwen2.5:14b "Hello"

# Check system load
htop

# Optimization:
# 1. Disable context compaction
# 2. Use smaller context window
# 3. Reduce batch size
# 4. Use GPU acceleration (if available)

# GPU Setup (NVIDIA):
# Install CUDA
# Run: ollama serve --gpu all

# Check GPU usage
nvidia-smi
watch -n1 'nvidia-smi'
```

---

# ⚡ PERFORMANCE OPTIMIZATION

## Tuning Parameters

### Model Configuration

```json
{
  "models": [{
    "id": "qwen2.5:14b",
    "params": {
      "num_ctx": 32768,          // Context window
      "num_gqa": 8,              // Group query attention
      "num_gpu": -1,             // GPU layers (-1 = all)
      "num_thread": 4,           // CPU threads
      "repeat_penalty": 1.1,     // Penalize repetition
      "top_k": 40,               // Top-k sampling
      "top_p": 0.9,              // Top-p (nucleus) sampling
      "temperature": 0.7         // Randomness
    }
  }]
}
```

### Memory Optimization

```json
{
  "memory": {
    "batchSize": 32,
    "cacheSize": "4GB",
    "compactionThreshold": 0.8,
    "compressionEnabled": true,
    "ttl": 86400
  }
}
```

### Scaling Configuration

| Parameter | Single-User | Multi-User | Enterprise |
|-----------|------------|-----------|-----------|
| max_concurrent | 1 | 3-5 | 10+ |
| context_window | 16k | 32k | 64k |
| batch_size | 8 | 32 | 128 |
| cache_size | 2GB | 8GB | 32GB |
| request_timeout | 30s | 60s | 120s |

## Performance Metrics

```bash
# Monitor in real-time
watch -n1 'echo "=== Ollama Stats ===" && \
  curl -s http://localhost:11434/api/stats && \
  echo "=== System Stats ===" && \
  free -h && \
  top -b -n1 | head -15'
```

---

## 📞 Support & Documentation

- **Official Ollama Docs**: https://ollama.com
- **OpenClaw GitHub**: https://github.com/openclaw/openclaw
- **NEO AI GitHub**: https://github.com/your-repo/neo-ai
- **Community**: Discord/Slack/Forum

---

**Status**: ✅ Production Ready  
**Last Updated**: May 7, 2026  
**Version**: 3.0 - Enterprise Grade  

*This blueprint is comprehensive and battle-tested. Use it as reference for your deployment!*
