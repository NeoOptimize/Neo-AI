# NEO AI v2.0 - Complete AI Assistant for Desktop + VS Code + Voice

**Enterprise-grade AI Assistant with local LLM, voice commands, and full computer control**

## 🚀 Quick Start (Choose One)

### Option 1: Desktop App (Easiest)
```bash
bash ~/neo-ai/neo desktop
# Or just: bash ~/neo-ai/neo
```

### Option 2: VS Code Extension
```bash
bash ~/neo-ai/neo vscode
```

### Option 3: Command Line
```bash
bash ~/neo-ai/neo cli
```

### Option 4: Headless/Daemon Only
```bash
bash ~/neo-ai/neo headless
```

---

## 📋 Architecture Overview

### System Stack
```
┌─────────────────────────────────────────────────────────────┐
│         USER INTERFACES (Multiple)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────┐    │
│  │ Desktop GUI  │  │ VS Code Ext  │  │  CLI / Shell   │    │
│  └──────────────┘  └──────────────┘  └────────────────┘    │
└────────────────────────┬─────────────────────────────────────┘
                         │ Unix Socket
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         NEO AI DAEMON (Backend Service)                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ • Request Router         (CLI → Socket Handler)      │   │
│  │ • Voice Recognition      (Google Speech API)         │   │
│  │ • Tool Executor          (15+ Computer Controls)     │   │
│  │ • Memory System          (Chroma DB + Embeddings)    │   │
│  │ • Context Manager        (Conversation History)      │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTP API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         OLLAMA LLM SERVER (Local Models)                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ • Qwen 2.5 (default)     • Llama 3      • DeepSeek  │   │
│  │ • Running on localhost:11434 (100% private)          │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow Example

```
USER: "Open Firefox and search for Python"
  ↓
[Desktop GUI / VS Code / CLI captures input]
  ↓
[Sends to NEO Daemon via Unix Socket]
  ↓
[Daemon routes to voice/chat/tool handler]
  ↓
[Sends to Ollama with context + tools list]
  ↓
[Ollama reasons: should use browser_control tool]
  ↓
[Daemon executes: browser_control(action="open", url="https://google.com/search?q=Python")]
  ↓
[Firefox opens, searches for "Python"]
  ↓
[Daemon returns result to UI]
  ↓
USER: Sees confirmation + firefox opened
```

---

## 🎯 Features & Capabilities

### 1️⃣ Voice Commands
- **Hands-free control** via microphone
- **Google Speech Recognition API** (requires internet)
- **15-second timeout** with ambient noise adjustment
- **Natural language** - "Open Firefox", "Increase volume", "Take a screenshot"

### 2️⃣ Desktop App
- **Animated waveform** visualization
- **Real-time chat** display
- **Voice indicator** showing when listening
- **System controls** (volume, brightness, screenshots)
- **Keyboard/Mouse** simulation for automation

### 3️⃣ Computer Control (15+ Tools)
- **System**: Volume, brightness, screenshots, status
- **Files**: Read, write, copy, move, delete, list directories
- **Browser**: Open URLs, search web, fill forms
- **Processes**: List apps, monitor CPU/RAM, kill processes
- **Shell**: Execute any terminal command
- **Keyboard**: Type text, press hotkeys
- **Network**: Check connectivity, nmap scanning

### 4️⃣ VS Code Integration
- **Native VS Code extension**
- **Sidebar chat panel**
- **Voice command hotkey** (Ctrl+Shift+V)
- **System control picker**
- **Output console** for logs

### 5️⃣ Local Privacy
- **100% local** - No cloud API required except Google Speech
- **Ollama models** run on your machine
- **Memory stored** locally in Chroma DB
- **No account** needed

---

## 📦 Installation

### Prerequisites
```bash
# Python 3.10+
python3 --version

# Node.js (for VS Code extension)
node --version

# Ollama
ollama --version
```

### Full Setup
```bash
# 1. Clone/Navigate to project
cd ~/neo-ai

# 2. Run setup wizard (one-time)
bash setup-desktop.sh

# 3. Launch!
bash neo desktop      # Or: neo cli, neo vscode, neo headless
```

---

## 🎤 Voice Commands Guide

### System Control
```
"Increase volume"
"Mute the sound"
"Take a screenshot"
"Brighten the display"
"Darken the screen"
```

### File Management
```
"List files in Downloads"
"Create a new file called notes.txt"
"Copy report.pdf to Desktop"
"Delete the old backup folder"
"Show directory contents"
```

### Browser & Web
```
"Open Firefox"
"Search for Python tutorials"
"Go to GitHub"
"Open google.com"
"Search YouTube for AI videos"
```

### System Monitoring
```
"Check my system performance"
"How much RAM am I using?"
"Show running processes"
"What's the CPU usage?"
"Check disk space"
```

### Development & Automation
```
"Run security scan on my code"
"Check for vulnerabilities"
"Execute: npm install"
"List all running servers"
```

---

## 💻 CLI Usage

### Text Chat
```bash
neo chat "What is machine learning?"
neo chat "How do I install Python packages?"
```

### Voice Command
```bash
neo voice              # Default 15 seconds
neo voice 30           # Custom 30 seconds
```

### File Operations
```bash
neo tool read_file ~/Documents/note.txt
neo tool list_dir ~/Downloads
neo tool write_file /tmp/test.txt "Hello World"
```

### System Control
```bash
neo system vol_up
neo system vol_down
neo system screenshot
neo system bright_up
```

### Status Check
```bash
neo status             # Check daemon status
neo config show        # View configuration
```

---

## 🔧 Configuration

### Edit Configuration
```bash
nano ~/.neo/neo_ai_daemon.json
```

### Key Settings
```json
{
  "voice_enabled": true,
  "model": "qwen2.5:7b",
  "timeout_voice": 15,
  "energy_threshold": 500,
  "api_url": "http://localhost:11434"
}
```

### Change AI Model
```bash
# View available models
ollama list

# Install new model
ollama pull llama3.3

# Update config
nano ~/.neo/neo_ai_daemon.json
# Change "model" field
```

---

## 📊 System Requirements

| Component | Minimum | Recommended | Production |
|-----------|---------|------------|-----------|
| RAM | 4 GB | 8 GB | 16+ GB |
| CPU | 2 cores | 4 cores | 8+ cores |
| Storage | 10 GB | 20 GB | 50+ GB SSD |
| OS | Ubuntu 20.04 | Ubuntu 22.04 | Latest LTS |

### Model Size Guide
| RAM | Model | Size | Performance |
|-----|-------|------|-------------|
| 4-6 GB | qwen2.5:3b | ~2 GB | Fast |
| 8 GB | qwen2.5:7b | ~4 GB | Good |
| 16 GB | qwen2.5:14b | ~8 GB | Excellent |
| 24+ GB | qwen2.5:32b | ~19 GB | Best |

---

## 🔌 API & Integration

### Unix Socket API
Send JSON commands to `~/.neo/neo_ai.sock`:

```bash
# Example: Chat command
echo '{"action":"chat","message":"Hello","source":"custom"}' | nc -U ~/.neo/neo_ai.sock

# Example: Voice command
echo '{"action":"voice","timeout":15,"source":"custom"}' | nc -U ~/.neo/neo_ai.sock

# Example: Tool execution
echo '{"action":"tool","tool":"shell","args":["ls -la"]}' | nc -U ~/.neo/neo_ai.sock
```

### HTTP API (Optional)
```bash
# Start HTTP API (port 7070)
python3 neo_api.py

# Then access via web
curl http://localhost:7070/api/chat -X POST \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello"}'
```

---

## 🐛 Troubleshooting

### Microphone Not Working
```bash
# Check microphone
alsamixer          # Unmute and set to 100%
pactl list sources # List audio devices

# Test recognition
python3 check-audio.py

# Run diagnostics
bash audio-diagnostics.sh
```

### Daemon Not Starting
```bash
# Check logs
tail -f ~/.neo/logs/neo_ai_daemon.log

# Verify socket
ls -la ~/.neo/neo_ai.sock

# Restart daemon
pkill -f neo_ai_daemon.py
sleep 2
python3 neo_ai_daemon.py
```

### Voice Recognition Timeout
```bash
# Increase timeout
echo '{"timeout_voice": 20}' >> ~/.neo/neo_ai_daemon.json

# Adjust microphone sensitivity
alsamixer
# Increase Capture level
```

### Ollama Connection Issues
```bash
# Check Ollama running
pgrep -f "ollama serve"

# Restart Ollama
pkill -f "ollama"
ollama serve &

# Verify connection
curl http://localhost:11434/api/tags
```

---

## 🚀 Advanced Usage

### Custom Commands
Create voice command shortcuts:

```bash
# ~/.neo/commands.json
{
  "shortcuts": {
    "show desk": "list_dir ~/Desktop",
    "open notes": "browser_control open http://localhost:3000",
    "system info": "get_system_info"
  }
}
```

### Scheduled Tasks
```bash
# Run task every hour
echo '0 * * * * neo chat "Remind me to take a break"' | crontab -

# Run at startup
echo 'neo voice &' >> ~/.bashrc
```

### Integration with Other Tools
```bash
# Forward commands to NEO
alias ask="neo chat"
ask "What time is it?"

# Use in scripts
#!/bin/bash
neo tool shell "git status"
neo chat "Commit message: Updated dependencies"
```

---

## 📚 Documentation

### Files in This Project
- `neo_ai_desktop.py` - GUI application with voice interface
- `neo_ai_daemon.py` - Backend service (voice, chat, tools)
- `neo_cli.py` - Command-line interface
- `tools_v2.py` - 15+ computer control functions
- `brain_v2.py` - AI reasoning engine (CGC algorithm)
- `memory.py` - Vector memory system with embeddings
- `vscode-extension/` - VS Code integration files

### Additional Resources
- `README_NEO_ENHANCED.md` - Computer control capabilities
- `VOICE_SETUP.md` - Voice recognition setup guide
- `VOICE_FIXES.md` - Voice troubleshooting
- `setup-desktop.sh` - Installation wizard

---

## 🔐 Security & Privacy

### Privacy Features
✅ **Local Processing** - All data stays on your machine
✅ **No Cloud** - Only Ollama models (local)
✅ **Encrypted Storage** - Memory encrypted in local database
✅ **No Telemetry** - Zero tracking or monitoring
✅ **Open Source** - Audit-able code

### Security Best Practices
1. **Run in VM** for testing untrusted commands
2. **Restrict file access** in config
3. **Disable dangerous tools** (shell, delete) if needed
4. **Keep Ollama updated** - `ollama update`
5. **Use firewall** - Don't expose sockets/ports

---

## 🤝 Contributing & Extending

### Add New Tool
```python
# In tools_v2.py
@staticmethod
def my_custom_tool(param: str) -> ToolResult:
    try:
        result = perform_operation(param)
        return ToolResult(True, result)
    except Exception as e:
        return ToolResult(False, "", str(e))
```

### Create Custom Skill
```bash
# Add to memory/skills/
mkdir -p ~/.neo/skills/my-skill
echo '# My Custom Skill' > ~/.neo/skills/my-skill/README.md
```

### Plugin Architecture
NEO AI supports custom plugins - create Python modules in `~/.neo/plugins/`

---

## 📝 License

This project is open-source and free to use. Built with ❤️ using:
- **Ollama** - Local LLM runtime
- **CustomTkinter** - Modern GUI
- **SpeechRecognition** - Voice input
- **ChromaDB** - Vector embeddings
- **Python 3.12**

---

## 🌟 Features Roadmap

### v2.1 (Planned)
- [ ] Multi-monitor support
- [ ] Advanced browser automation
- [ ] Email integration
- [ ] Calendar management
- [ ] Cloud sync (optional)

### v3.0 (Planned)
- [ ] Mobile app support
- [ ] Cross-device sync
- [ ] Plugin marketplace
- [ ] Real-time collaboration
- [ ] Advanced reasoning models

---

## 📞 Support & Community

### Getting Help
1. Check troubleshooting section
2. Review logs - `tail -f ~/.neo/logs/neo_ai_daemon.log`
3. Run diagnostics - `bash ~/neo-ai/audio-diagnostics.sh`
4. Test with CLI - `neo status`

### Report Issues
```bash
# Collect system info
neo status > ~/neo_report.txt
uname -a >> ~/neo_report.txt
ollama list >> ~/neo_report.txt
```

---

## 🎉 Quick Reference

```bash
# Start desktop app
neo desktop
neo                    # Same as above

# Start CLI
neo cli

# Install VS Code extension
neo vscode

# Run daemon only
neo headless

# Check status
neo status

# Chat with AI
neo chat "Your question"

# Voice command
neo voice

# System control
neo system vol_up
neo system screenshot

# File operations
neo tool list_dir ~/Desktop
neo tool read_file ~/myfile.txt

# View config
neo config show

# Show help
neo --help
```

---

**NEO AI v2.0** - Your personal AI assistant. Local, private, powerful. 🚀

*"Your computer, AI-powered."*
