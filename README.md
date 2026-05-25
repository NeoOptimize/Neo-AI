# NEO AI v3.0 — Neural Execution Operator

> **Revolutionary AI Assistant for Zenthralix Lab**  
> A modern, cyberpunk-styled AI interface powered by Ollama and FastAPI with real-time metrics, voice input, and advanced command system.

---

## 🎯 Features

- **🧠 Multi-Model Support** — Run 15+ LLM models locally (Neo, Qwen, Llama, Gemma, and more)
- **⚡ Real-Time Metrics** — CPU, RAM, Disk, Network monitoring with live sparklines
- **🎤 Voice Input** — Speech-to-text with Indonesian language support (Web Speech API)
- **💬 Streaming Responses** — Token-by-token LLM responses with Markdown rendering
- **🔌 WebSocket Integration** — Bi-directional chat and metrics streaming
- **📊 System Monitoring** — Top processes, network I/O, system information dashboard
- **🎨 Cyberpunk UI** — Modern, dark theme with neon accents and hex grid background
- **⌨️ Command System** — Built-in commands: `/help`, `/clear`, `/refresh`, and more
- **🚀 One-Command Setup** — Automatic Ollama installation and model downloading

---

## 📋 Requirements

### System Requirements
- **OS:** Linux, macOS, or Windows (WSL2)
- **CPU:** 2+ cores (4+ recommended for LLM performance)
- **RAM:** 4GB minimum, 8GB+ recommended
- **Disk:** 5GB+ free space (for Ollama models)
- **GPU:** Optional but recommended (CUDA/Metal support for acceleration)

### Software Requirements
- Python 3.10+
- Pip (Python package manager)
- Curl or wget

---

## 🚀 Quick Start (2 Minutes)

### Option 1: Automated Setup (Recommended)

```bash
# Clone repository
git clone https://github.com/NeoOptimize/Neo-AI.git
cd Neo-AI

# Run automated setup
chmod +x install.sh
./install.sh
```

The `install.sh` script will:
1. ✅ Check system compatibility
2. ✅ Download and install Ollama (if not present)
3. ✅ Start Ollama service
4. ✅ Pull default models (neo:latest, neo-light:latest)
5. ✅ Create Python virtual environment
6. ✅ Install dependencies
7. ✅ Launch Neo AI dashboard

### Option 2: Manual Setup

```bash
# 1. Install Ollama
curl https://ollama.ai/install.sh | sh

# 2. Start Ollama service
ollama serve &

# 3. Clone Neo AI
git clone https://github.com/NeoOptimize/Neo-AI.git
cd Neo-AI

# 4. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Pull models
ollama pull neo:latest
ollama pull neo-light:latest

# 7. Start Neo AI server
cd neo-core
python3 neo_server.py

# 8. Open browser
# Visit http://localhost:8765 in your browser
```

---

## 📦 Installation Details

### Automated Ollama Setup

The `install-ollama.sh` script handles:

```bash
./scripts/install-ollama.sh
```

**Features:**
- ✅ Detects OS (Linux/macOS/WSL)
- ✅ Downloads Ollama installer
- ✅ Installs system-wide
- ✅ Starts Ollama service automatically
- ✅ Verifies installation with health check
- ✅ Pulls default models asynchronously

**Default Models:**
| Model | Size | Speed | Use Case |
|-------|------|-------|----------|
| `neo-light:latest` | 892MB | ⚡ Fast | Quick responses, chat |
| `neo:latest` | 5.8GB | 🚀 Balanced | General purpose, reasoning |
| `qwen3:0.6b` | 490MB | ⚡ Very Fast | Mobile, low-resource |
| `llama3:latest` | 4.34GB | 🚀 Balanced | Code, reasoning |
| `gemma3:1b` | 760MB | ⚡ Fast | Lightweight inference |

### Model Management

```bash
# List available models
ollama list

# Pull a new model
ollama pull llama3:latest

# Remove a model
ollama rm model-name:version

# Check model details
ollama show neo:latest
```

---

## 🎮 Usage Guide

### Starting Neo AI

```bash
# From neo-ai directory
cd neo-core
python3 neo_server.py
```

**Output:**
```
[NEO Core] FastAPI Server starting on http://127.0.0.1:8765
[NEO Core] Ollama connected ✓
[NEO Core] WebSocket ready ✓
```

**Access:** Open http://localhost:8765 in your browser

### Dashboard Features

#### 1. System Metrics Panel
- **CPU Usage** — Realtime percentage with frequency
- **Memory** — RAM usage with available capacity
- **Storage** — Disk usage with free space
- **Network** — Upload/Download speed (KB/s)

#### 2. Chat Interface
- Type messages or use `/commands`
- Voice input button for speech recognition
- Auto-resize textarea
- Character counter
- Model selector (top-right)

#### 3. Command Menu

```
/help              → Display available commands
/clear             → Clear chat history
/refresh           → Refresh system status
/bytehunter [cmd]  → Advanced security operations
```

### Voice Input

1. Click the 🎤 button
2. Speak your message (Indonesian or English)
3. Response will auto-send

---

## ⚙️ Configuration

### Server Port

Edit `neo-core/neo_server.py`:
```python
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8765)  # Change 8765 to desired port
```

### Default Model

Edit `neo-core/neo_server.py`:
```python
DEFAULT_MODEL = "neo:latest"  # Change to preferred model
```

### System Prompt

Edit `neo-core/neo_server.py`:
```python
SYSTEM_PROMPT = """
You are NEO, a Revolutionary AI Assistant...
"""
```

### Ollama Configuration

File: `~/.ollama/models` (or platform-specific location)

To use a different Ollama instance:
```python
OLLAMA_BASE = "http://custom-ollama-server:11434"
```

---

## 🔌 API Endpoints

### REST API

**Base URL:** `http://localhost:8765`

#### Health Check
```bash
GET /health
```
Response: `{"status": "healthy", "ollama_running": true, ...}`

#### System Status
```bash
GET /api/status
```
Response: Full metrics + Ollama info

#### Available Models
```bash
GET /api/models
```
Response: List of available Ollama models

#### Chat (Non-streaming)
```bash
POST /api/chat
Content-Type: application/json

{
  "message": "Hello",
  "model": "neo:latest",
  "temperature": 0.7,
  "max_tokens": 2048
}
```

#### Metrics Only
```bash
GET /api/metrics
```
Response: Real-time system metrics

### WebSocket API

#### Chat Stream
```javascript
const ws = new WebSocket('ws://localhost:8765/ws/chat');
ws.send(JSON.stringify({
  message: "Your question here",
  model: "neo:latest",
  system_prompt: "..."
}));
```

#### Metrics Stream
```javascript
const ws = new WebSocket('ws://localhost:8765/ws/monitor');
// Receives metrics every 3 seconds
```

---

## 📁 Project Structure

```
neo-ai/
├── neo-core/                    # Backend server
│   ├── neo_server.py            # FastAPI main app
│   ├── neo_dashboard.html       # Web UI dashboard
│   └── bytehunter_bridge.py     # Integration layer
├── scripts/
│   ├── install.sh               # Main installer
│   ├── install-ollama.sh        # Ollama auto-installer
│   └── setup-models.sh          # Model setup script
├── venv/                        # Python virtual environment
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── LICENSE                      # MIT License
└── .gitignore                   # Git ignore rules
```

---

## 🛠️ Troubleshooting

### Issue: "Ollama is not running"

**Solution:**
```bash
# Start Ollama service
ollama serve

# Or check if it's already running
ps aux | grep ollama
```

### Issue: "Connection refused" on WebSocket

**Solution:**
1. Ensure Neo AI server is running (`python3 neo_server.py`)
2. Check port 8765 is not in use: `lsof -i :8765`
3. Clear browser cache and reload page

### Issue: "Model not found" error

**Solution:**
```bash
# Pull the model
ollama pull neo:latest

# Verify installation
ollama list
```

### Issue: Slow responses / High CPU

**Solution:**
- Use smaller model: `neo-light:latest`
- Reduce `temperature` (0.3-0.5 for faster, consistent responses)
- Check available RAM: `free -h`
- Enable GPU acceleration (see below)

### Issue: Voice input not working

**Solution:**
- Use Chrome, Edge, or Safari (Firefox has limited support)
- Check microphone permissions in browser
- Verify language set to Indonesian or English

---

## ⚡ Performance Optimization

### GPU Acceleration

Ollama automatically detects NVIDIA/AMD GPUs.

**CUDA (NVIDIA):**
```bash
# Install CUDA toolkit
# Ollama will use it automatically
```

**Metal (macOS/Apple Silicon):**
Ollama uses Metal acceleration automatically on compatible Macs.

### Model Selection

| Need | Model | Size | Speed |
|------|-------|------|-------|
| **Fast chat** | neo-light | 892MB | ⚡⚡⚡ |
| **General purpose** | neo | 5.8GB | ⚡⚡ |
| **Code generation** | llama3 | 4.34GB | ⚡⚡ |
| **Lightweight** | qwen3 | 490MB | ⚡⚡⚡ |

### Reduce Response Time

1. **Lower max_tokens:** Reduce from 2048 to 1024
2. **Adjust temperature:** 0.3-0.5 for deterministic responses
3. **Use smaller model:** neo-light:latest
4. **Enable GPU:** For faster inference

---

## 🔐 Security

### Local-Only Deployment

By default, Neo AI listens only on `127.0.0.1` (localhost).

**To expose externally:**
```python
# In neo_server.py
uvicorn.run(app, host="0.0.0.0", port=8765)
```

⚠️ **Warning:** Only expose with proper authentication/firewall!

### Environment Variables

```bash
# Optional: Set custom Ollama host
export OLLAMA_HOST=http://remote-ollama:11434

# Optional: Set Neo AI port
export NEO_PORT=8765
```

---

## 📊 System Requirements by Model

| Model | Size | RAM Min | Recommended | GPU Benefit |
|-------|------|---------|-------------|-------------|
| neo-light | 892MB | 2GB | 4GB | Yes |
| qwen3 | 490MB | 2GB | 4GB | Yes |
| gemma3 | 760MB | 2GB | 4GB | Yes |
| neo | 5.8GB | 6GB | 12GB | High |
| llama3 | 4.34GB | 6GB | 12GB | High |

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) file for details.

---

## 💬 Support

### Issues & Bugs
- Open an issue on [GitHub Issues](https://github.com/NeoOptimize/Neo-AI/issues)
- Include: OS version, Python version, error message, reproduction steps

### Questions & Discussions
- Start a [GitHub Discussion](https://github.com/NeoOptimize/Neo-AI/discussions)
- Check [FAQ](#faq) section below

### Documentation
- API Reference: See [API Endpoints](#-api-endpoints) section
- Configuration: See [Configuration](#-configuration) section

---

## 📚 FAQ

### Q: Can I use Neo AI without internet?
**A:** Yes! Once models are downloaded, everything runs locally. No cloud dependency.

### Q: What happens if Ollama crashes?
**A:** Neo AI will show "Ollama not running" message. Restart with `ollama serve`.

### Q: Can I use multiple GPU cards?
**A:** Ollama automatically distributes across available GPUs (NVIDIA/AMD).

### Q: How do I update Neo AI?
```bash
cd neo-ai
git pull origin main
pip install -r requirements.txt  # If dependencies changed
```

### Q: Can I change the port?
**A:** Yes, edit `neo-core/neo_server.py` and change the port in the `uvicorn.run()` call.

### Q: How much disk space do I need?
**A:** 
- Neo AI code: ~50MB
- Neo Light model: 892MB
- Neo full model: 5.8GB
- Total minimum: 7GB free space

### Q: Does this work on Windows?
**A:** Yes! Use WSL2 (Windows Subsystem for Linux 2):
```bash
wsl --install Ubuntu
# Then follow Linux installation
```

---

## 🎯 Roadmap

- [ ] Multi-user sessions
- [ ] Model fine-tuning UI
- [ ] Advanced analytics dashboard
- [ ] Export chat history (PDF/JSON)
- [ ] Dark/Light theme toggle
- [ ] Plugin system
- [ ] Docker containerization
- [ ] Kubernetes deployment guide

---

## 🙏 Acknowledgments

- **Ollama** — Local LLM execution engine
- **FastAPI** — Modern Python web framework
- **psutil** — System metrics library
- **FontAwesome** — Icon library

---

## 📞 Contact

**Zenthralix Lab**  
- GitHub: [@NeoOptimize](https://github.com/NeoOptimize)
- Repository: [Neo-AI](https://github.com/NeoOptimize/Neo-AI)

---

**Last Updated:** May 26, 2026  
**NEO AI Version:** 3.0.0

---

*"The future is now. NEO AI makes it possible."*
