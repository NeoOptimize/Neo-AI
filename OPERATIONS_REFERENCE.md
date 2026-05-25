# NEO AI - Complete Computer Operations Reference

**31 Advanced Computer Control Operations**

---

## SYSTEM CONTROL (6 operations)

### Volume & Audio
| Operation | Command | Example |
|-----------|---------|---------|
| Volume Up | `system_control(vol_up)` | Increase volume 5% |
| Volume Down | `system_control(vol_down)` | Decrease volume 5% |
| Mute/Unmute | `system_control(vol_mute)` | Toggle mute |

### Display
| Operation | Command | Example |
|-----------|---------|---------|
| Brightness Up | `system_control(bright_up)` | Increase brightness 10% |
| Brightness Down | `system_control(bright_down)` | Decrease brightness 10% |
| Screenshot | `system_control(screenshot)` | Capture screen to /tmp/neo_snap.png |

---

## KEYBOARD & MOUSE INPUT (8 operations)

### Keyboard
| Operation | Command | Example |
|-----------|---------|---------|
| Press Hotkey | `press_hotkey(keys)` | `press_hotkey("alt+tab")` |
| Type Text | `type_text(text)` | `type_text("Hello")` |

### Mouse
| Operation | Command | Example |
|-----------|---------|---------|
| Click | `mouse_click(x, y, button)` | `mouse_click(100, 200, "left")` |
| Move | `mouse_move(x, y, duration)` | `mouse_move(500, 400, 0.5)` |
| Drag | `mouse_drag(x1, y1, x2, y2)` | `mouse_drag(100, 100, 200, 200)` |
| Get Position | `get_mouse_position()` | Returns "x,y" format |

### Windows
| Operation | Command | Example |
|-----------|---------|---------|
| List Windows | `list_windows()` | Get all open windows |
| Focus Window | `focus_window(name)` | `focus_window("VS Code")` |
| Close Window | `close_window(name)` | `close_window("Firefox")` |
| Maximize | `maximize_window(name)` | `maximize_window("Chrome")` |

---

## APPLICATION CONTROL (4 operations)

### Launching Applications
| Operation | Command | Example |
|-----------|---------|---------|
| Open App | `open_app(app_name)` | `open_app("firefox")` |
| VS Code File | `vscode_open_file(path, line)` | `vscode_open_file("/home/user/main.py", 42)` |
| VS Code Folder | `vscode_open_folder(path)` | `vscode_open_folder("/home/user/project")` |
| VS Code Command | `vscode_run_command(cmd)` | `vscode_run_command("editor.action.formatDocument")` |

---

## FILE MANAGEMENT (8 operations)

### Basic Operations
| Operation | Command | Example |
|-----------|---------|---------|
| List Directory | `list_dir(path)` | `list_dir("~/Documents")` |
| Read File | `read_file(path)` | `read_file("/etc/hosts")` |
| Write File | `write_file(path, content)` | `write_file("~/test.txt", "Hello")` |
| Copy File | `copy_file(src, dst)` | `copy_file("~/original.txt", "~/backup.txt")` |
| Move File | `move_file(src, dst)` | `move_file("~/old.txt", "~/new.txt")` |
| Delete File | `delete_file(path)` | `delete_file("~/temporary.txt")` |

### Search Operations
| Operation | Command | Example |
|-----------|---------|---------|
| Search Files | `search_files(pattern, dir)` | `search_files("*.py", "~/project")` |
| Find Text | `find_text_in_files(text, dir)` | `find_text_in_files("import os", "~/")` |

---

## SYSTEM MONITORING (5 operations)

### Information Retrieval
| Operation | Command | Example |
|-----------|---------|---------|
| System Info | `get_system_info()` | CPU, memory, disk, network stats |
| List Processes | `list_processes()` | Show top 20 processes |
| Network Info | `get_network_info()` | IP addresses, interfaces |
| Check Port | `check_port(host, port)` | `check_port("localhost", 8080)` |
| Shell Command | `shell(command)` | `shell("uptime")` |

### Process Management
| Operation | Command | Example |
|-----------|---------|---------|
| Kill Process | `kill_process(pid)` | `kill_process(12345)` |

---

## DEVELOPMENT & GIT (5 operations)

### Git Operations
| Operation | Command | Example |
|-----------|---------|---------|
| Clone Repo | `git_clone(url, dest)` | `git_clone("https://github.com/user/repo.git", "~/repos")` |
| Git Status | `git_status(path)` | `git_status("~/my-project")` |

### Code Analysis
| Operation | Command | Example |
|-----------|---------|---------|
| Analyze Code | `analyze_code(path)` | Security scan with bandit |
| Network Scan | `nmap(target, opts)` | `nmap("192.168.1.1", "-sV -sC")` |

### Terminal Operations
| Operation | Command | Example |
|-----------|---------|---------|
| Run in Terminal | `run_in_terminal(cmd, app)` | `run_in_terminal("npm install", "gnome-terminal")` |

---

## BROWSER OPERATIONS (1 operation)

| Operation | Command | Example |
|-----------|---------|---------|
| Open URL | `browser_control("open", url)` | `browser_control("open", "https://github.com")` |
| Web Search | `browser_control("search", text)` | `browser_control("search", "python tutorial")` |

---

## OPERATION EXAMPLES

### Example 1: Open Project and Run Tests
```python
# Using NEO voice command:
"Open my project in VS Code and run the test suite"

# This executes:
vscode_open_folder("~/my-project")
run_in_terminal("npm test", "gnome-terminal")
```

### Example 2: System Diagnostics
```python
# Command: "Check system health"

# This executes:
system_info = get_system_info()           # Get CPU/memory/disk
processes = list_processes()               # Top processes
network = get_network_info()               # Network status
port_80 = check_port("localhost", 80)     # Check webserver
```

### Example 3: File Management
```python
# Command: "Search for Python files and backup them"

# This executes:
search_results = search_files("*.py", "~/projects")
for file in search_results:
    copy_file(file, f"~/backup/{file}")
```

### Example 4: Git Operations
```python
# Command: "Clone the NEO repository and check its status"

# This executes:
git_clone("https://github.com/Vasco0x4/Neo-AI.git", "~/neo-clone")
git_status("~/neo-clone")
```

### Example 5: Code Analysis
```python
# Command: "Analyze this project for security issues"

# This executes:
analyze_code("~/my-app")
# Returns security findings with bandit
```

---

## PARAMETERS & OPTIONS

### Common Parameters

| Parameter | Type | Example | Notes |
|-----------|------|---------|-------|
| `path` | string | "~/documents" | Expands ~ to home dir |
| `x, y` | integer | 100, 200 | Screen coordinates in pixels |
| `button` | string | "left" | "left", "right", "middle" |
| `keys` | string | "ctrl+c" | Hotkey combinations |
| `text` | string | "hello" | Any text input |
| `command` | string | "ls -la" | Shell commands |
| `duration` | float | 0.5 | Seconds for animation |

### Return Values

All operations return `ToolResult` object:

```python
result = mouse_click(100, 200)

result.success    # bool - True if successful
result.output     # str - Operation output/result
result.error      # str - Error message if failed
```

---

## PERFORMANCE GUIDE

### Fast Operations (<50ms)
- Mouse operations (click, move)
- Keyboard input (type, hotkey)
- Get mouse position
- Window list

### Medium Operations (50-500ms)
- File operations (read, write, copy)
- List directory
- Process list
- Network check

### Slow Operations (>500ms)
- System info (requires polling)
- Code analysis (scans files)
- Network scan (nmap)
- Git operations (network dependent)

---

## SECURITY TIPS

✅ **Safe Operations:**
- File operations on user directories
- Reading configuration files
- System information queries
- Voice input processing

⚠️ **Careful Operations:**
- Process killing (verify PID first)
- File deletion (use confirmation)
- Shell commands (validate input)
- Code analysis (may detect sensitive code)

❌ **Avoid:**
- System critical files
- Sudo/root commands
- Network penetration testing on others' systems
- Accessing protected files

---

## TROUBLESHOOTING

### Tool Not Found
```
Error: unknown tool: my_tool
```
**Solution:** Check TOOL_SCHEMAS has the tool documented

### Operation Timeout
```
Error: Connection timeout
```
**Solution:** Increase timeout or check daemon is running

### Permission Denied
```
Error: Permission denied
```
**Solution:** Use proper file permissions, avoid /root or system dirs

### Mouse Not Moving
```
Error: No display device
```
**Solution:** Need X11 or Wayland display server

### Voice Not Recognized
```
Error: No audio input
```
**Solution:** Check microphone, verify PulseAudio/ALSA

---

## BATCH OPERATIONS

### Chain Multiple Operations
```python
# Open file, make changes, save, run tests
vscode_open_file("~/src/main.py", 1)
type_text("# New comment\n")
press_hotkey("ctrl+s")
run_in_terminal("npm test", "gnome-terminal")
```

### Conditional Operations
```python
# Check port, if open then list connections
port_status = check_port("localhost", 8080)
if port_status.success:
    shell("netstat -tlnp | grep 8080")
```

### Error Recovery
```python
# Try operation, handle errors gracefully
result = delete_file("~/temp.txt")
if not result.success:
    print(f"Failed: {result.error}")
    # Try alternative approach
    shell("rm ~/temp.txt")
```

---

## QUICK REFERENCE COMMANDS

```bash
# Get help for any operation
NEO: "Help with mouse operations"

# List all available operations
NEO: "What tools can you use?"

# Check operation status
NEO: "Can you access VS Code?"

# Verify system state
NEO: "What's the current system status?"

# Test operations
NEO: "Test file operations"
```

---

**For more details, see AUDIT_REPORT.md and VSCODE_SETUP_GUIDE.md**
