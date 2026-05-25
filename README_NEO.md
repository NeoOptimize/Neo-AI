# 🤖 N.E.O AI - Voice Command AI Assistant

**Neo AI-like Voice Interface with Local Ollama Integration**

A powerful desktop voice command application that lets you interact with local AI models just like Neo AI from Iron Man. Fully customizable, privacy-focused, and runs completely on your machine.

---

## 🚀 Quick Start

### Option 1: Launch GUI (Recommended for first-time)
```bash
bash ~/neo-ai/launch-neo-ai.sh
```

### Option 2: Start as Background Daemon
```bash
# Start daemon
systemctl --user start neo-ai

# Enable auto-start on login
systemctl --user enable neo-ai

# View logs
journalctl --user -u neo-ai -f
```

### Option 3: Command Line Interface
```bash
python3 ~/neo-ai/neo_ai_client.py "what is machine learning?"
```

### Option 4: Launch from Application Menu
Search for "NEO AI" in your desktop application menu

---

## ✨ Features

- **🎤 Voice Input**: Real-time speech recognition with Google Speech API
- **🔊 Voice Output**: Text-to-speech responses (optional)
- **🧠 Local AI**: Powered by Ollama - runs entirely on your machine
- **💾 Memory**: Remembers conversation history
- **🎨 Beautiful UI**: Neo AI-style interface with animated waveforms
- **⚡ Fast**: Response caching and optimized model selection
- **🔒 Privacy**: No data sent to external services
- **🖥️ Desktop Integration**: Easy application menu integration
- **🔌 Daemon Mode**: Run as background service
- **🌐 IPC Support**: Control via Unix socket

---

## 🔧 Configuration

### Location
```
~/.neo/
├── logs/              # Application logs
├── memory/            # Conversation history
├── neo_ai_daemon.json # Daemon configuration
└── neo_ai.sock        # Unix socket for IPC
```

### Models Available
The system automatically detects all Ollama models. Current models:
- `codellama:7b-instruct` - Fast code completion
- `qwen2.5-coder:7b` - Code and text understanding
- `llama3.1:8b` - General purpose
- `deepseek-r1:1.5b` - Lightweight
- `nomic-embed-text` - Embeddings

### Voice Recognition Settings
- Language: English (configurable)
- Timeout: 15 seconds
- Threshold: Auto-adjusted for ambient noise
- API: Google Speech Recognition

---

## 💬 Usage Examples

### Voice Commands
```
"What is the capital of France?"
"Write a Python function to sort an array"
"Explain machine learning in simple terms"
"Generate a bash script to backup files"
"What are the benefits of microservices?"
```

### Text Commands
```python
~/neo-ai/neo_ai_client.py "create a react component"
```

---

## 🎮 GUI Controls

### Main Interface
| Control | Function |
|---------|----------|
| 🎤 VOICE COMMAND | Start listening for voice input |
| Text Input | Type commands manually |
| SEND | Submit text command |
| ⚙️ SETTINGS | View system status and models |

### Keyboard Shortcuts
| Shortcut | Action |
|----------|--------|
| `Enter` | Send text command |
| `Esc` | Cancel listening |
| `Ctrl+C` | Close application |

---

## 🛠️ Daemon Management

### Start Daemon
```bash
systemctl --user start neo-ai
```

### Stop Daemon
```bash
systemctl --user stop neo-ai
```

### Check Status
```bash
systemctl --user status neo-ai
```

### View Logs
```bash
# Last 50 lines
journalctl --user -u neo-ai -n 50

# Real-time logs
journalctl --user -u neo-ai -f

# File logs
tail -f ~/.neo/logs/neo_ai_daemon.log
```

### Enable Auto-start
```bash
systemctl --user enable neo-ai
```

---

## 📡 Client-Daemon Communication

### Send Command via CLI
```bash
python3 ~/neo-ai/neo_ai_client.py "your command here"
```

### Send Command via Socket (Advanced)
```bash
# Using netcat
echo '{"command":"hello","id":"123"}' | nc -U ~/.neo/neo_ai.sock

# Using Python
python3 -c "
import socket, json
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/home/zenthralix/.neo/neo_ai.sock')
sock.sendall(json.dumps({'command':'test'}).encode())
print(sock.recv(4096))
"
```

---

## 🔌 Ollama Integration

### Check Ollama Status
```bash
# Is Ollama running?
pgrep -f "ollama serve"

# API health check
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve &

# Pull additional models
ollama pull llama2
ollama pull neural-chat
```

### Configure Model
Edit `~/.config/Continue/config.json`:
```json
{
  "models": [
    {
      "title": "My Model",
      "provider": "ollama",
      "model": "codellama:7b-instruct",
      "apiBase": "http://localhost:11434",
      "contextLength": 8192
    }
  ]
}
```

---

## 🐛 Troubleshooting

### Issue: "Ollama not available"
```bash
# Start Ollama
ollama serve &

# Verify API
curl http://localhost:11434/api/tags
```

### Issue: "Microphone not detected"
```bash
# List audio devices
arecord -l

# Install audio support (if needed)
sudo apt install alsa-utils pulseaudio

# Test microphone
arecord -d 2 test.wav && aplay test.wav
```

### Issue: Voice recognition not working
```bash
# Check internet connection (for Google API)
ping 8.8.8.8

# Try alternative: Use text input instead
# Or configure offline speech recognition
```

### Issue: GUI not launching
```bash
# Activate venv and check for errors
source ~/neo-ai/venv/bin/activate
python3 ~/neo-ai/neo_ai_desktop.py

# Check dependencies
pip list | grep customtkinter
```

### Issue: Daemon won't start
```bash
# Reload systemd
systemctl --user daemon-reload

# Check logs
journalctl --user -u neo-ai -n 100

# Manual start to see errors
~/neo-ai/venv/bin/python3 ~/neo-ai/neo_ai_daemon.py
```

---

## 📊 Performance Tips

1. **First Response Slow**: Normal (10-30s) - model loading from disk
2. **Subsequent Responses**: Much faster (2-5s)
3. **Use Smaller Models**: `qwen2.5-coder:1.5b` for faster response
4. **Keep Ollama Running**: Daemon auto-starts on system boot
5. **Monitor Resources**: Check `~/.neo/logs/neo_ai_daemon.log`

---

## 🔐 Security & Privacy

✅ **All data stored locally**
✅ **No external API calls** (except Google Speech API for voice)
✅ **No telemetry**
✅ **Conversation logs saved to local database**
✅ **Full control over your data**

**To fully disable voice recognition API**:
- Use text input only
- Or configure offline speech recognition

---

## 📚 File Structure

```
neo-ai/
├── neo_ai_desktop.py      # GUI Application
├── neo_ai_daemon.py       # Background Service
├── neo_ai_client.py       # CLI Client
├── launch-neo-ai.sh       # Launcher Script
├── setup-desktop.sh           # Installation Wizard
├── requirements_desktop.txt   # Python Dependencies
├── brain_v2.py               # AI Brain (CGC Agent)
├── memory.py                 # Conversation Memory
├── tools_v2.py               # Tool Definitions
├── config_v2.py              # Configuration
└── README.md                 # This file
```

---

## 🔄 Updates & Maintenance

### Update Dependencies
```bash
source ~/neo-ai/venv/bin/activate
pip install --upgrade -r ~/neo-ai/requirements_desktop.txt
```

### Reset Configuration
```bash
rm -rf ~/.neo
mkdir -p ~/.neo/{logs,memory,cache}
```

### Reinstall Everything
```bash
bash ~/neo-ai/setup-desktop.sh
```

---

## 🚀 Advanced Usage

### Custom Models
```bash
# Pull any Ollama model
ollama pull neural-chat
ollama pull orca-mini

# Use in configuration
# Edit ~/.config/Continue/config.json
```

### Batch Commands
```bash
# Send multiple commands
for cmd in "hello" "how are you" "goodbye"; do
    python3 ~/neo-ai/neo_ai_client.py "$cmd"
done
```

### Integration with Other Tools
```bash
# Pipe commands
echo "write hello world in python" | xargs neo_ai_client.py

# Use in scripts
response=$(python3 ~/neo-ai/neo_ai_client.py "what time is it?")
echo "AI Says: $response"
```

---

## 📝 Logs & Debugging

### Application Logs
```bash
tail -f ~/.neo/logs/neo_ai_daemon.log
```

### Systemd Logs
```bash
journalctl --user -u neo-ai -f
```

### Enable Debug Mode
Edit `neo_ai_daemon.py` and set:
```python
logging.basicConfig(level=logging.DEBUG)
```

---

## 💡 Tips & Tricks

1. **Voice Clarity**: Speak clearly near the microphone
2. **Command Format**: Use natural language
3. **Model Selection**: Smaller models = faster responses
4. **Context**: Each conversation has memory (previous messages)
5. **API Key**: Not needed - uses local Ollama
6. **Offline Mode**: Works completely offline (no internet needed)

---

## 🤝 Support

### Check Status
```bash
systemctl --user status neo-ai
curl http://localhost:11434/api/tags
```

### View Errors
```bash
journalctl --user -u neo-ai --no-pager
tail -100 ~/.neo/logs/neo_ai_daemon.log
```

### Restart Service
```bash
systemctl --user restart neo-ai
```

---

## 📄 License & Credits

This is part of the NEO Assistant project.
Built with local Ollama, Python, and CustomTkinter.

---

## 🎯 Next Steps

1. ✅ Installation complete
2. 🎤 Test voice input
3. 📝 Try text commands  
4. ⚙️ Customize in settings
5. 🚀 Enable auto-start
6. 💾 Review conversation history

**Happy commanding! 🚀**

---

**Last Updated**: May 7, 2026
**Version**: 2.0 (Neo AI Edition)
