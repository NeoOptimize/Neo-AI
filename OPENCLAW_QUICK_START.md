# OpenClaw + NEO AI - Quick Start Guide

## Installation Complete! ✅

You now have a fully functional **OpenClaw-like AI agent** powered by local Ollama models.

---

## 🎯 5-Minute Quick Start

### 1. Start the Desktop App
```bash
bash ~/neo-ai/neo desktop
```
- Click the **"🎤 VOICE COMMAND"** button
- Speak naturally into your microphone
- Watch it respond and execute commands

### 2. Start OpenClaw Gateway (Background)
```bash
openclaw daemon
```
- Starts on port 18789
- Runs in background
- Access via CLI, socket, or WebSocket

### 3. Test with CLI
```bash
neo chat "Hello, what can you do?"
neo voice          # Trigger voice input
neo system vol_up  # Control volume
```

---

## 🎤 Voice Commands to Try

```
"Hello NEO"
"Take a screenshot"
"What time is it?"
"Open Firefox"
"Increase volume"
"List files in Downloads"
"Create a new file called notes.txt"
```

---

## 📊 System Architecture

```
┌─────────────────────────────────┐
│   Your Voice / Text Input       │
└────────────────┬────────────────┘
                 │
         ┌───────▼────────┐
         │  NEO AI Desktop│
         │   OR CLI       │
         │   OR VS Code   │
         └───────┬────────┘
                 │
         ┌───────▼──────────┐
         │ NEO AI Daemon    │
         │ (Unix Socket)    │
         └───────┬──────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
    ▼            ▼            ▼
┌────────┐ ┌────────┐ ┌────────┐
│Ollama  │ │Tools   │ │Memory  │
│Models  │ │(15+)   │ │(Vector)│
└────────┘ └────────┘ └────────┘
```

---

## 🔧 OpenClaw Commands

| Command | Purpose |
|---------|---------|
| `openclaw start` | Start gateway (foreground) |
| `openclaw daemon` | Start gateway (background) |
| `openclaw stop` | Stop gateway |
| `openclaw status` | Check if running |
| `openclaw logs` | View live logs |
| `openclaw config` | Show configuration |

---

## 🎮 NEO AI Commands

| Command | Purpose |
|---------|---------|
| `neo desktop` | Launch GUI app |
| `neo cli` | Launch CLI |
| `neo vscode` | Setup VS Code |
| `neo headless` | Daemon only |
| `neo chat "msg"` | Send text message |
| `neo voice` | Trigger voice input |
| `neo system vol_up` | Control volume |
| `neo status` | Check status |

---

## 📁 File Locations

```
~/.openclaw/
├── config.json          # Main configuration
├── gateway.log          # Gateway logs
├── workspace/
│   ├── SOUL.md          # Agent personality
│   └── memory/          # Agent memory
└── logs/

~/.neo/
├── neo_ai.sock          # IPC socket
├── neo_ai_daemon.json   # NEO config
├── neo_ai_daemon.log    # Daemon logs
├── memory/              # Experiences
├── cache/               # Models cache
└── chroma_v2/           # Vector DB

~/neo-ai/
├── neo                  # Main launcher
├── neo_cli.py           # CLI code
├── neo_ai_desktop.py    # GUI code
├── openclaw_bridge.py   # Bridge code
└── README_*             # Documentation
```

---

## 🚀 Common Workflows

### Workflow 1: Morning Routine
```bash
# Desktop app with voice
bash ~/neo-ai/neo desktop

# Say: "Good morning! What's today's schedule?"
# AI: Opens calendar, shows today's events
```

### Workflow 2: Development
```bash
# VS Code with voice
bash ~/neo-ai/neo vscode
# Press Ctrl+Shift+V

# Say: "Generate a Python function to sort a list"
# AI: Creates function in editor
```

### Workflow 3: Automation
```bash
# Start background agent
openclaw daemon

# Use CLI
neo chat "Remind me every day at 9 AM to take a break"
# AI: Sets up automation

# Reminder runs automatically even when you're not using the computer
```

### Workflow 4: Chat Interface
```bash
# Terminal-based chat
bash ~/neo-ai/neo cli

# neo> chat "What's the weather?"
# Output: Today's temperature and conditions...
```

---

## 🎯 Computer Control Examples

**System:**
```
"Increase volume by 50%"
"Mute the sound"
"Take a screenshot"
"Brighten the screen"
```

**Files:**
```
"List files in Desktop"
"Create a file called report.txt"
"Copy document.pdf to Downloads"
"Show directory structure"
```

**Browser:**
```
"Open Firefox"
"Search for Python tutorials"
"Go to GitHub"
"Open Google and search for AI"
```

**Development:**
```
"Run git status"
"Execute npm install"
"Check system performance"
"List running processes"
```

---

## ⚙️ Configuration

### Change AI Model
Edit `~/.openclaw/config.json`:
```json
{
  "models": {
    "default": "llama3.1:8b"  # Change this
  }
}
```

Available models:
- `qwen2.5:7b` (default - best balance)
- `llama3.1:8b` (high quality)
- `codellama:7b` (for coding)
- `deepseek-r1:1.5b` (lightweight)

### Customize Agent Personality
Edit `~/.openclaw/workspace/SOUL.md`:
```markdown
## Name
Your Agent Name

## Capabilities
- List what it can do

## Rules
- Safety guidelines
```

### Adjust Voice Settings
Edit `~/.neo/neo_ai_daemon.json`:
```json
{
  "voice_enabled": true,
  "timeout_voice": 15,
  "energy_threshold": 500
}
```

---

## 🐛 Troubleshooting

### Gateway not starting
```bash
openclaw logs
# Check error message

# Make sure Ollama is running
ollama serve &

# Restart
openclaw stop
openclaw daemon
```

### Voice not working
```bash
# Check microphone
alsamixer

# Run diagnostics
bash ~/neo-ai/audio-diagnostics.sh

# Test audio
arecord -d 3 test.wav
aplay test.wav
```

### Daemon offline
```bash
# Check status
neo status

# View logs
tail -f ~/.neo/logs/neo_ai_daemon.log

# Restart
bash ~/neo-ai/neo desktop
```

### No models available
```bash
# List models
ollama list

# Download model
ollama pull qwen2.5:7b

# Verify
ollama serve
# Should start without errors
```

---

## 💡 Pro Tips

1. **Use voice** for hands-free operation - speak naturally
2. **Background mode** - `openclaw daemon` for always-on agent
3. **Switch models** for different tasks (coding vs chat)
4. **Check logs** - `openclaw logs` shows real-time activity
5. **Edit config** - customize for your needs
6. **Privacy** - everything runs locally, no data leaves your machine

---

## 🔒 Security Notes

✅ **Local Only** - No cloud connections except voice recognition
✅ **Private Data** - All conversations stay on your machine
✅ **Configurable** - Restrict dangerous operations
✅ **Logged** - All actions tracked for transparency

⚠️ **Be Careful With:**
- Shell commands (can be restricted in config)
- File deletion (requires confirmation)
- Browser automation (respects website policies)

---

## 📚 Full Documentation

For complete details, see:
- `README_COMPLETE_SETUP.md` - Full installation guide
- `README_NEO_ENHANCED.md` - Computer control features
- `VOICE_SETUP.md` - Voice configuration
- `VOICE_FIXES.md` - Troubleshooting

---

## 🎉 You're Ready!

Your OpenClaw-powered AI agent is ready to use.

**Recommended next step:**
```bash
bash ~/neo-ai/neo desktop
```

Then try a voice command:
```
"Hello NEO!"
```

Enjoy your local AI assistant! 🚀

---

*NEO AI v2.0 - Your personal computer control agent. Local. Private. Powerful.*
