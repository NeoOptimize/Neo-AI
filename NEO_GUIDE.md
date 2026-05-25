# 🤖 NEO - Neural Execution Operator
## Neo-like AI Assistant with Interactive UI

---

## 📋 Overview

**NEO** is a sophisticated AI assistant system inspired by Neo from Iron Man, featuring:

- ✅ **Voice Commands** - Speak naturally to control your system
- ✅ **Intelligent Chat** - Multi-turn conversations with local LLM
- ✅ **Computer Control** - Screenshot, process management, system info
- ✅ **Interactive UI** - Sleek Neo-like interface in VS Code or web browser
- ✅ **Local Processing** - All AI runs locally via Ollama (no cloud dependencies)
- ✅ **Real-time Streaming** - Instant responses and feedback

---

## 🚀 Quick Start

### Option 1: Interactive Neo CLI (Recommended)

```bash
bash ~/neo-ai/launch-neo.sh
```

This launches the complete Neo experience with:
- Voice command mode
- Interactive chat
- System control menu
- Model status monitoring
- Web UI access

### Option 2: VS Code Extension

1. **Reload VS Code** (Ctrl+Shift+P → "Reload Window")
2. **Open NEO Chat Panel** (Ctrl+Shift+N)
3. **Voice Input** (Ctrl+Shift+V)
4. **System Control** (Ctrl+Shift+S)

### Option 3: Standalone Python

```bash
cd ~/neo-ai
source neo-ai/venv/bin/activate
python neo.py
```

---

## 🎤 Voice Commands

### How to Use Voice Mode

1. Click the **🎤 microphone button**
2. Speak clearly when the indicator shows "Listening..."
3. NEO processes and responds with text output
4. System can act on voice-based commands

### Example Voice Commands

```
"What is machine learning?"
"Write a Python function to sort an array"
"Take a screenshot"
"Show current system processes"
"Explain REST APIs"
"Generate a bash backup script"
```

---

## 💬 Chat Mode

### Interactive Text Conversation

```bash
# Launch chat mode (happens automatically in Neo)
# Type commands and press Enter
# Type 'exit' to return to menu
```

### Chat Features

- **Multi-turn Conversations** - Maintains context across multiple exchanges
- **Code Generation** - Generate Python, Bash, JavaScript, etc.
- **Explanations** - Ask for technical explanations in simple terms
- **Code Analysis** - Paste code and ask for improvements
- **Writing** - Help with documentation, emails, and writing

---

## ⚙️ System Control

### Available Controls

```
1. Take Screenshot      - Capture current screen
2. List Processes       - Show running processes
3. System Info          - Display system details
4. File Operations      - List, read, and manage files
5. Terminal Commands    - Execute shell commands
```

### Example Commands

```
"Take a screenshot"
"Show me running processes"
"What is my system info?"
"List files in Downloads"
"Run a disk usage report"
```

---

## 🔧 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   User Interface Layer                   │
├─────────────────────────────────────────────────────────┤
│  • VS Code Extension (Webview)                          │
│  • Neo CLI (Terminal)                                │
│  • Web UI (Browser)                                     │
└────────────────────┬────────────────────────────────────┘
                     │ Unix Socket
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  NEO Daemon Layer                         │
├─────────────────────────────────────────────────────────┤
│  • neo_ai_daemon.py                                     │
│  • Socket Communication Handler                          │
│  • Voice Processing Pipeline                             │
│  • Command Routing                                       │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┼───────────┐
         ▼           ▼           ▼
    ┌────────┐  ┌────────┐  ┌────────┐
    │ Voice  │  │  Chat  │  │ System │
    │ Engine │  │ Engine │  │ Engine │
    └────┬───┘  └────┬───┘  └────┬───┘
         │           │           │
         └───────────┼───────────┘
                     ▼
         ┌─────────────────────┐
         │   Ollama LLM        │
         │ (localhost:11434)   │
         │                     │
         │ qwen2.5-coder       │
         │ 1.5B Parameters     │
         │ 4-bit Quantized     │
         └─────────────────────┘
```

---

## 📊 Component Details

### 1. Voice Engine
- **Input**: Microphone audio
- **Processing**: Speech-to-text conversion
- **Output**: Transcribed text to AI
- **Tech**: Whisper.cpp / PyAudio

### 2. Chat Engine
- **Input**: Text queries or voice transcripts
- **Processing**: LLM inference via Ollama
- **Output**: Contextual responses
- **Model**: qwen2.5-coder:1.5b

### 3. System Engine
- **Input**: System control commands
- **Processing**: OS command execution
- **Output**: Screenshots, process info, file operations
- **Scope**: Safe, sandboxed execution

---

## 🎮 Keyboard Shortcuts

### VS Code Integration
| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+N` | Open NEO Chat Panel |
| `Ctrl+Shift+V` | Start Voice Input |
| `Ctrl+Shift+S` | System Control Menu |
| `Ctrl+Shift+T` | Tool Execution Menu |

### CLI Commands (in Neo menu)
| Option | Feature |
|--------|---------|
| `1` | Voice Command Mode |
| `2` | Chat Mode |
| `3` | System Control |
| `4` | Take Screenshot |
| `5` | Model Status |
| `6` | Open Web UI |
| `7` | Exit |

---

## 🔌 Socket Communication Protocol

### Message Format

```json
{
  "action": "chat|voice|screenshot",
  "message": "user input (for chat)",
  "timeout": 15,
  "source": "vscode|neo|extension"
}
```

### Response Format

```json
{
  "success": true,
  "response": "text output",
  "transcribed_text": "voice input (for voice)",
  "output": "command output",
  "error": "error message if failed"
}
```

---

## 🛠️ Configuration

### Environment Variables

```bash
# Daemon socket location
NEO_SOCKET_PATH=~/.neo/neo_ai.sock

# Ollama configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:1.5b-instruct-q4_K_M

# Python paths
PYTHONPATH=/home/zenthralix/neo-ai
```

### Daemon Configuration

Edit settings in neo_ai_daemon.py:

```python
SOCKET_PATH = os.path.expanduser("~/.neo/neo_ai.sock")
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5-coder:1.5b-instruct-q4_K_M"
VOICE_TIMEOUT = 15
```

---

## 📋 System Requirements

### Hardware
- **CPU**: 2+ cores (faster for LLM inference)
- **RAM**: 4GB minimum (8GB+ recommended)
- **Storage**: 5GB for model + system

### Software
- **Python**: 3.12+
- **Node.js**: 18.19+
- **VS Code**: 1.85.0+
- **Ollama**: Latest version
- **Audio**: Working microphone + speakers

### Network
- **Ollama API**: http://localhost:11434 (local)
- **Socket**: ~/.neo/neo_ai.sock (local)
- **No external cloud required**

---

## 🐛 Troubleshooting

### Issue: "Command 'neo.startChat' not found"

**Solution**: Rebuild and reinstall extension
```bash
cd ~/neo-ai/vscode-extension
npm run compile
code --install-extension neo-ai-assistant-2.0.0.vsix --force
```

### Issue: Daemon not responding

**Solution**: Restart daemon
```bash
pkill -f neo_ai_daemon
cd ~/neo-ai && source neo-ai/venv/bin/activate
python neo_ai_daemon.py &
```

### Issue: Voice input not working

**Solution**: Check audio settings
```bash
# Test microphone
ffmpeg -f alsa -i default -t 3 test.wav

# Check Ollama whisper support
curl http://localhost:11434/api/tags
```

### Issue: Slow responses

**Solutions**:
1. Ensure Ollama model is fully loaded
2. Close other applications
3. Check disk space
4. Use faster model: `nomic-embed-text` for embeddings

---

## 📈 Performance Tuning

### For Faster Responses

1. **Pre-load Model**
   ```bash
   ollama pull qwen2.5-coder:1.5b-instruct-q4_K_M
   ollama run qwen2.5-coder
   ```

2. **Increase Cache**
   ```bash
   export OLLAMA_KEEP_ALIVE=24h
   ```

3. **Use GPU** (if available)
   ```bash
   # Ollama automatically uses GPU if available
   # Verify: nvidia-smi (if NVIDIA GPU)
   ```

---

## 🔐 Security & Privacy

### Local Processing
- ✅ All AI inference happens locally
- ✅ No data sent to cloud
- ✅ No internet required
- ✅ Complete privacy control

### Safe Execution
- ✅ Commands sandboxed
- ✅ File access restricted
- ✅ Network calls monitored
- ✅ Logs available for audit

---

## 📚 Advanced Usage

### Custom Commands

Edit `neo_ai_daemon.py` to add custom actions:

```python
def handle_custom_action(self, message):
    """Handle custom action from UI"""
    if message.get('action') == 'my_action':
        # Your code here
        return {'success': True, 'output': result}
```

### Extending Chat Behavior

Add system prompts in daemon:

```python
SYSTEM_PROMPT = """You are NEO, a Neo-like AI assistant...
[Your custom instructions]"""
```

### Creating Custom Tools

Add to system control menu:

```python
def custom_tool(self):
    """Custom tool implementation"""
    # Your code
    return result
```

---

## 📖 Additional Resources

### Documentation Files
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Full installation steps
- [VSCODE_SETUP_GUIDE.md](VSCODE_SETUP_GUIDE.md) - VS Code extension setup
- [OPERATIONS_REFERENCE.md](OPERATIONS_REFERENCE.md) - Complete operations guide
- [QUICKSTART.txt](QUICKSTART.txt) - Quick reference card

### Support
- **Issues**: Check daemon logs: `tail -f /tmp/neo_daemon.log`
- **Debug**: Enable verbose mode in daemon
- **Help**: Inline command help with `help` command

---

## 🎯 Use Cases

### Development
- Generate boilerplate code
- Explain complex algorithms
- Debug code issues
- Write documentation

### System Administration
- Monitor system health
- Execute admin commands
- Automate routine tasks
- Troubleshoot issues

### General Assistance
- Answer questions
- Write content
- Brainstorm ideas
- Learn new concepts

---

## 🔄 Update & Maintenance

### Check Version
```bash
code --version  # VS Code
node --version  # Node.js
python --version  # Python
ollama --version  # Ollama
```

### Update Components
```bash
# Update Ollama
ollama pull qwen2.5-coder:latest

# Update Python dependencies
pip install --upgrade -r requirements.txt

# Update VS Code extension
bash ~/neo-ai/deploy-neo.sh
```

---

## 📝 License & Credits

NEO - Neural Execution Operator  
Version 2.0 - Production Ready  
Licensed under the project license

Built with:
- Ollama - Local LLM Engine
- qwen2.5-coder - Base Model
- VS Code - Development Environment
- Python - Core Backend

---

## 🚀 Next Steps

1. **Launch Neo**: `bash ~/neo-ai/launch-neo.sh`
2. **Try Voice**: Click the 🎤 button
3. **Chat**: Type natural language commands
4. **Control**: Access system tools
5. **Explore**: Discover capabilities

---

## 💡 Tips & Tricks

### Voice Tips
- Speak clearly and naturally
- Use short, specific commands
- Pause between sentences
- Repeat if not recognized

### Chat Tips
- Ask follow-up questions
- Provide context for better responses
- Ask for code with specific language
- Request explanations in different styles

### System Tips
- Check model status before heavy tasks
- Monitor system resources
- Keep Ollama running in background
- Use voice for hands-free operation

---

**NEO is ready to assist. How can I help you?** 🤖✨
