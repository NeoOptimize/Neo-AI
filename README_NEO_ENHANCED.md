# NEO AI v2.0 - Advanced Computer Control Agent

**OpenClaw-like AI Agent for Desktop Computer Control**

NEO AI is now a fully autonomous computer control agent that can operate your entire desktop environment, similar to OpenClaw but completely free and integrated with your existing voice-controlled interface.

## 🚀 Quick Start

```bash
# Launch enhanced computer control version
bash ~/neo-ai/launch-neo-ai-enhanced.sh

# Or test capabilities first
python3 ~/neo-ai/demo-computer-control.py
```

## 🎯 Computer Control Capabilities

### System Control
- **Volume Control**: `vol_up`, `vol_down`, `vol_mute`
- **Display**: `bright_up`, `bright_down`
- **Screenshots**: `screenshot` (saves to `/tmp/neo_snap.png`)

### Keyboard & Mouse
- **Text Input**: Type any text via keyboard simulation
- **Hotkeys**: Press combinations like `ctrl+c`, `alt+tab`, `win+d`
- **Application Control**: Open any GUI application

### Browser Control
- **Open URLs**: Navigate to any website
- **Web Search**: Search Google directly
- **Form Filling**: Automated web interactions

### File Management
- **Read/Write Files**: Full file I/O operations
- **Directory Listing**: Browse folder contents
- **Copy/Move/Delete**: Complete file management
- **Path Operations**: Handle absolute and relative paths

### System Monitoring
- **Performance**: CPU, memory, disk usage
- **Network**: Bandwidth monitoring
- **Resources**: Real-time system statistics

### Process Management
- **List Processes**: View all running applications
- **Process Control**: Terminate processes by PID
- **System Health**: Monitor application performance

### Security & Development
- **Network Scanning**: Nmap port scanning
- **Code Analysis**: Security vulnerability checks
- **Shell Commands**: Execute any terminal command

## 🎤 Voice Commands Examples

Your NEO AI now understands natural language commands:

### System Control
- *"Take a screenshot"*
- *"Increase volume by 20%"*
- *"Mute the sound"*

### File Operations
- *"List files in my Downloads folder"*
- *"Create a new file called notes.txt"*
- *"Copy this file to the desktop"*

### Web & Applications
- *"Open Firefox and search for Python tutorials"*
- *"Open the calculator app"*
- *"Go to YouTube and search for AI videos"*

### System Monitoring
- *"Check my system performance"*
- *"How much RAM am I using?"*
- *"Show me running processes"*

### Development
- *"Run security scan on my code"*
- *"Check for vulnerabilities in this file"*
- *"Execute: ls -la"*

## 🛠️ Technical Architecture

### Core Components
- **Voice Interface**: Speech recognition with Google API
- **CGC Brain**: Cognitive Goal Completion planning engine
- **Tool System**: 15+ computer control functions
- **Memory System**: Experience-based learning
- **Daemon Service**: Background processing via Unix socket

### Tool Categories
```
System Control    → Volume, brightness, screenshots
Input Control     → Keyboard, mouse, hotkeys
Browser Control   → Web navigation, search
File Management   → CRUD operations, directory browsing
System Info       → Performance monitoring
Process Control   → Application management
Security          → Network scanning, code analysis
Shell Integration → Terminal command execution
```

### Integration Points
- **Ollama**: Local LLM backend (Qwen, Llama, DeepSeek)
- **ChromaDB**: Vector memory for learning
- **PulseAudio**: Audio system integration
- **X11/Wayland**: Desktop environment control

## 🔧 Advanced Configuration

### Custom Tools
Add new capabilities in `tools_v2.py`:

```python
@staticmethod
def your_custom_tool(param: str) -> ToolResult:
    try:
        # Your implementation
        return ToolResult(True, "Success message")
    except Exception as e:
        return ToolResult(False, "", str(e))
```

### Model Selection
Configure different AI models in `config_v2.py`:

```python
MODELS = {
    "chat": "qwen2.5:latest",      # General conversation
    "coder": "deepseek-coder",     # Programming tasks
    "reasoning": "qwen2.5:32b"     # Complex reasoning
}
```

### Voice Optimization
Fine-tune speech recognition in `neo_ai_desktop.py`:

```python
self.recognizer.energy_threshold = 500    # Sensitivity
self.recognizer.phrase_threshold = 0.05   # Phrase detection
```

## 📊 Performance & Resources

### System Requirements
- **RAM**: 8GB minimum, 16GB recommended
- **CPU**: 4 cores minimum
- **Storage**: 10GB for models + data
- **OS**: Linux (Ubuntu/Debian preferred)

### Recommended Models by RAM
| RAM | Model | Performance | Use Case |
|-----|-------|-------------|----------|
| 8GB | Qwen 3B | Fast | Basic tasks |
| 16GB | Qwen 7B | Good | General use |
| 24GB+ | Qwen 32B | Excellent | Complex tasks |

## 🔒 Privacy & Security

- **Local Processing**: All AI runs on your machine
- **No Cloud Data**: Commands never leave your computer
- **Secure Storage**: Memory encrypted in local database
- **Permission Control**: Tools respect system permissions

## 🚀 Future Enhancements

### Planned Features
- **Multi-Monitor Support**: Control multiple displays
- **Advanced Browser Automation**: Full webpage interaction
- **Calendar Integration**: Schedule management
- **Email Control**: Send/receive automation
- **Cloud Sync**: Optional backup to personal cloud

### Integration Options
- **Telegram Bot**: Remote control via messaging
- **REST API**: Web interface for control
- **Plugin System**: Community tool extensions
- **Multi-Platform**: Windows/Mac support

## 🆘 Troubleshooting

### Voice Not Working
```bash
# Check microphone
alsamixer                    # Unmute and set to 100%
pactl list sources          # Verify audio devices

# Test recognition
python3 check-audio.py      # Run diagnostics
```

### Tools Not Working
```bash
# Check dependencies
pip install pyautogui psutil  # Install required packages

# Test tools
python3 demo-computer-control.py  # Run capability test
```

### Performance Issues
```bash
# Monitor resources
htop                         # Check CPU/memory usage

# Optimize model
ollama pull qwen2.5:3b       # Use smaller model
```

## 📚 Documentation

- `VOICE_SETUP.md` - Voice recognition setup
- `VOICE_FIXES.md` - Troubleshooting guide
- `demo-computer-control.py` - Capability demonstration
- `tools_v2.py` - Complete tool reference

## 🤝 Contributing

NEO AI is open-source. Enhance capabilities by:

1. Adding new tools in `tools_v2.py`
2. Improving voice recognition
3. Adding new AI model integrations
4. Creating automation workflows

---

**NEO AI v2.0** - Your personal computer control agent, completely free and running locally. Transform your desktop into an intelligent, voice-controlled environment! 🚀