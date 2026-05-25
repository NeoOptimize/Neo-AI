# NEO AI VS Code Integration Guide

## Quick Start

### 1. Install NEO AI Extension

```bash
# Navigate to extension directory
cd ~/neo-ai/vscode-extension

# Install dependencies
npm install

# Compile TypeScript
npm run compile

# Package extension
npm run package

# Install in VS Code
code --install-extension neo-ai-assistant-2.0.0.vsix
```

### 2. Start NEO Daemon

```bash
# Make sure Ollama is running
ollama serve &

# Start NEO daemon in background
python3 ~/neo-ai/neo_ai_daemon.py &

# Or start in foreground for debugging
python3 ~/neo-ai/neo_ai_daemon.py
```

### 3. Verify Extension is Loaded

- Open VS Code
- Look for **NEO AI** icon in Activity Bar (left sidebar)
- Status bar should show **$(mic) NEO AI**

---

## VS Code Commands

### Primary Commands

| Command | Shortcut | Action |
|---------|----------|--------|
| `NEO: Open Chat` | Ctrl+Shift+N | Open chat panel for text input |
| `NEO: Voice Command` | Ctrl+Shift+V | Activate voice input |
| `NEO: Toggle Voice` | - | Enable/disable voice mode |
| `NEO: System Control` | - | Volume, brightness, screenshot |
| `NEO: Take Screenshot` | - | Capture screen |
| `NEO: Run Tool` | - | Execute system tools |
| `NEO: Check Status` | - | Show daemon status |
| `NEO: Settings` | - | Open extension settings |
| `NEO: List Models` | - | Show available AI models |

### How to Use Commands

1. **Via Command Palette:**
   ```
   Ctrl+Shift+P (or Cmd+Shift+P on Mac)
   Type "NEO: " to see all commands
   ```

2. **Via Keyboard Shortcuts:**
   ```
   Ctrl+Shift+V - Quick voice command (default)
   Ctrl+Shift+N - Quick chat (default)
   ```

3. **Via Status Bar:**
   - Click the **$(mic) NEO AI** button in bottom right
   - Opens chat panel

---

## Chat Panel

### Features

- **Text Chat:** Type messages and press Enter
- **Voice Input:** Click 🎤 button to record voice command
- **Timestamps:** Each message shows when it was sent
- **Auto-scroll:** Chat automatically scrolls to newest message
- **Keyboard Shortcuts:**
  - Enter: Send message
  - Shift+Enter: New line
  - Ctrl+Shift+V: Voice input from chat

### Chat Panel Keybindings

| Keybinding | Action |
|------------|--------|
| Enter | Send message |
| Shift+Enter | Add line break |
| Ctrl+L | Clear chat |
| Esc | Close chat |

---

## System Control Menu

### Available Controls

```
📊 Volume
  ├─ $(arrow-up) Volume Up (5% increase)
  ├─ $(arrow-down) Volume Down (5% decrease)
  └─ $(mute) Mute Volume

💡 Brightness
  ├─ $(brightness) Brightness Up (10% increase)
  └─ $(brightness) Brightness Down (10% decrease)

📷 Media
  └─ $(camera) Take Screenshot (/tmp/neo_snap.png)
```

---

## Tool Menu

### Available Tools

| Tool | Description |
|------|-------------|
| 🔍 List Processes | Show running applications |
| 📁 List Directory | Browse folder contents |
| 📊 System Info | CPU, memory, disk, network stats |
| 🌐 Network Info | Network interfaces and IP |
| 💬 Custom Command | Run any shell command |

### Using Tools

1. Click **NEO: Run Tool** from command palette
2. Select tool from menu
3. For some tools (list_dir, custom command):
   - Enter path or command in input box
   - Results appear in NEO AI output panel

---

## Integration with Editor

### Open File from NEO

When NEO suggests a file to open:
```
Open ~/path/to/file.py at line 42
```

You can:
1. Click the suggestion in chat
2. Or use: `NEO: Open File in Editor` command

### Run Command in Terminal

When NEO suggests running a command:
```
Run: npm install
```

You can:
1. Click to execute in NEO terminal
2. Or use: `NEO: Run in Terminal` command

### VS Code Automation

Commands for VS Code automation:
```bash
# Open file
NEO: vscode_open_file /path/to/file.py 42

# Run VS Code command
NEO: vscode_run_command editor.action.formatDocument

# Open folder
NEO: vscode_open_folder ~/my-project
```

---

## Voice Command Examples

### File Operations
```
"Open file browser"
"List files in home directory"
"Search for python files"
"Delete temporary files"
```

### System Control
```
"Take a screenshot"
"Increase volume"
"Decrease brightness"
"Show running processes"
```

### Development
```
"Open Neo assistant project"
"Run tests"
"Commit changes"
"Start dev server"
```

### Coding
```
"Format this file"
"Go to line 50"
"Find all references"
"Show documentation"
```

---

## Settings & Configuration

### Extension Settings

Access via: VS Code Settings → Extensions → NEO AI

```json
{
  "neo.voiceEnabled": true,           // Enable voice input
  "neo.autoStartDaemon": false,       // Auto-start daemon
  "neo.daemonTimeout": 30,            // Socket timeout (seconds)
  "neo.outputChannel": "NEO AI",      // Output channel name
  "neo.statusBarEnabled": true,       // Show status bar item
  "neo.chatAutoScroll": true,         // Auto-scroll chat
  "neo.confirmDangerous": true,       // Confirm before delete
}
```

### Environment Variables

Create/edit `~/.neo/.env`:

```bash
# Model Configuration
NEO_MODEL_CODER=qwen2.5-coder:1.5b-instruct-q4_K_M
NEO_MODEL_PLANNER=qwen2.5-coder:1.5b-instruct-q4_K_M
NEO_MODEL_SECURITY=qwen2.5-coder:1.5b-instruct-q4_K_M

# API Configuration
NEO_API_URL=http://localhost:11434/v1
NEO_API_KEY=ollama

# Daemon Configuration
NEO_DAEMON_PORT=9999
NEO_LOG_LEVEL=INFO
```

---

## Troubleshooting

### Extension Not Showing Up

1. Check if VS Code version >= 1.85.0:
   ```bash
   code --version
   ```

2. Reload VS Code window:
   ```
   Ctrl+Shift+P → Developer: Reload Window
   ```

3. Check extension is installed:
   ```
   Ctrl+Shift+X → Search "NEO AI"
   ```

### Voice Not Working

1. Verify microphone is working:
   ```bash
   # Test with:
   arecord -f dat /tmp/test.wav
   Ctrl+C
   ```

2. Check if audio driver is loaded:
   ```bash
   aplay /usr/share/sounds/freedesktop/stereo/complete.oga
   ```

3. Restart daemon:
   ```bash
   pkill -f neo_ai_daemon
   python3 ~/neo-ai/neo_ai_daemon.py &
   ```

### Daemon Connection Failed

1. Verify daemon is running:
   ```bash
   ps aux | grep neo_ai_daemon
   ```

2. Check socket exists:
   ```bash
   ls -la ~/.neo/neo_ai.sock
   ```

3. Start daemon manually:
   ```bash
   cd ~/neo-ai
   python3 neo_ai_daemon.py
   ```

4. Check logs:
   ```bash
   tail -f ~/.neo/logs/neo_ai_daemon.log
   ```

### Ollama Model Not Found

1. List available models:
   ```bash
   ollama list
   ```

2. Download required model:
   ```bash
   ollama pull qwen2.5-coder:1.5b-instruct-q4_K_M
   ```

3. Verify Ollama is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

---

## Performance Tips

### Optimize for Speed

1. **Use smaller models** - 1.5B parameters is good for speed
2. **Reduce context** - Limit chat history
3. **Close unnecessary windows** - Reduce system load
4. **Use SSD** - Faster file operations
5. **More RAM** - Smoother model performance

### Reduce Memory Usage

1. **Disable ChromaDB** - Use SQLite only
2. **Limit buffer size** - Set in config
3. **Clear old experiences** - Prune old log entries
4. **Use quantized models** - q4 or q5 format

---

## Advanced Usage

### Custom Tool Creation

Create `~/.neo/custom_tools.py`:

```python
from tools_v2 import ToolResult

class CustomTools:
    @staticmethod
    def my_tool(param1: str) -> ToolResult:
        """My custom tool"""
        try:
            # Your implementation
            return ToolResult(True, f"Result: {param1}")
        except Exception as e:
            return ToolResult(False, "", str(e))
```

### Command Chaining

NEO can chain multiple operations:

```
"Open the project folder, list files, then run tests"
```

This will:
1. Open VS Code with project folder
2. List files in project
3. Run test command

### Scheduled Operations

Schedule commands to run later:

```
"Run backup in 5 minutes"
"Check email at 9 AM tomorrow"
```

---

## Support & Help

### Get Help in VS Code

1. **Help menu:** Click "Help" in command palette
2. **Documentation:** Open AUDIT_REPORT.md
3. **Tools reference:** View tools in Tree Provider
4. **Logs:** Check NEO AI output channel

### Report Issues

```bash
# Collect diagnostic info
neo-diag > ~/neo-diagnostics.txt

# Check extension status
code --list-extensions | grep neo

# View error logs
tail -100 ~/.neo/logs/*.log > ~/neo-errors.txt
```

### Get Support

- **GitHub Issues:** https://github.com/Vasco0x4/Neo-AI/issues
- **Documentation:** ~/neo-ai/README*.md
- **Audit Report:** ~/neo-ai/AUDIT_REPORT.md

---

## Next Steps

1. ✅ Install extension
2. ✅ Start daemon
3. ✅ Test basic commands
4. ✅ Try voice input
5. ✅ Explore system control
6. ✅ Integrate with your workflow
7. ✅ Configure settings
8. ✅ Create custom tools

---

**Enjoy using NEO AI in VS Code! 🚀**
