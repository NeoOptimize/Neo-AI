#!/usr/bin/env python3
"""NEO v2 Tools - Advanced Computer Operation Skills (Enhanced)
Provides comprehensive computer control including:
- System control (volume, brightness, screenshots)
- Mouse and keyboard operations
- Window management
- File operations
- Process management
- VS Code integration
- Network and system monitoring
"""
import subprocess
import shutil
import os
import json
import time
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

class ToolResult:
    def __init__(self, success: bool, output: str = "", error: str = ""):
        self.success = success
        self.output  = output
        self.error   = error

    def __repr__(self):
        status = "✅" if self.success else "❌"
        msg = self.output or self.error
        return f"{status} {msg[:120]}"
    
    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "output": self.output,
            "error": self.error
        }

def _installed(cmd: str) -> bool:
    return shutil.which(cmd) is not None

class NEOToolsV2:

    @staticmethod
    def shell(command: str, timeout: int = 60) -> ToolResult:
        try:
            r = subprocess.run(
                command, shell=True, capture_output=True,
                text=True, timeout=timeout, executable="/bin/bash",
            )
            return ToolResult(r.returncode == 0, (r.stdout + r.stderr).strip())
        except subprocess.TimeoutExpired:
            return ToolResult(False, "", "Timeout")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def read_file(path: str) -> ToolResult:
        try:
            return ToolResult(True, Path(path).expanduser().read_text()[:6000])
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def write_file(path: str, content: str) -> ToolResult:
        try:
            p = Path(path).expanduser()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
            return ToolResult(True, f"Written: {p}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Computer Control ──────────────────────────────────────
    @staticmethod
    def system_control(action: str, value: str = "") -> ToolResult:
        """Control system volume, brightness, etc."""
        actions = {
            "vol_up":   "amixer -D pulse sset Master 5%+",
            "vol_down": "amixer -D pulse sset Master 5%-",
            "vol_mute": "amixer -D pulse sset Master toggle",
            "bright_up":   "brightnessctl set +10%",
            "bright_down": "brightnessctl set 10%-",
            "screenshot":  "gnome-screenshot -f /tmp/neo_snap.png",
        }
        cmd = actions.get(action)
        if not cmd:
            return ToolResult(False, "", f"Unknown action: {action}")
        return NEOToolsV2.shell(cmd)

    @staticmethod
    def open_app(app_name: str) -> ToolResult:
        """Open a GUI application."""
        try:
            subprocess.Popen(f"nohup {app_name} >/dev/null 2>&1 &", shell=True)
            return ToolResult(True, f"Opening {app_name}...")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def press_hotkey(keys: str) -> ToolResult:
        """Press keyboard combinations."""
        try:
            import pyautogui
            key_list = [k.strip() for k in keys.split('+')]
            pyautogui.hotkey(*key_list)
            return ToolResult(True, f"Hotkey {keys} pressed.")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def type_text(text: str) -> ToolResult:
        """Type text as keyboard input."""
        try:
            import pyautogui
            pyautogui.write(text, interval=0.01)
            return ToolResult(True, "Text typed.")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Mouse Control ─────────────────────────────────────────
    @staticmethod
    def mouse_click(x: int, y: int, button: str = "left") -> ToolResult:
        """Click mouse at position (x, y)."""
        try:
            import pyautogui
            pyautogui.click(x, y, button=button)
            return ToolResult(True, f"Clicked at ({x}, {y}) with {button} button")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def mouse_move(x: int, y: int, duration: float = 0.5) -> ToolResult:
        """Move mouse to position (x, y)."""
        try:
            import pyautogui
            pyautogui.moveTo(x, y, duration=duration)
            return ToolResult(True, f"Moved mouse to ({x}, {y})")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def mouse_drag(x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> ToolResult:
        """Drag mouse from (x1, y1) to (x2, y2)."""
        try:
            import pyautogui
            pyautogui.drag(x2 - x1, y2 - y1, duration=duration)
            return ToolResult(True, f"Dragged from ({x1}, {y1}) to ({x2}, {y2})")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def get_mouse_position() -> ToolResult:
        """Get current mouse position."""
        try:
            import pyautogui
            x, y = pyautogui.position()
            return ToolResult(True, f"{x},{y}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Window Management ─────────────────────────────────────
    @staticmethod
    def list_windows() -> ToolResult:
        """List all open windows."""
        try:
            result = subprocess.run(
                "wmctrl -l",
                shell=True, capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                return ToolResult(True, result.stdout.strip())
            return ToolResult(False, "", "wmctrl not available")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def focus_window(window_name: str) -> ToolResult:
        """Focus on a window by name."""
        try:
            cmd = f'wmctrl -a "{window_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
            if result.returncode == 0:
                return ToolResult(True, f"Focused window: {window_name}")
            return ToolResult(False, "", f"Window '{window_name}' not found")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def close_window(window_name: str) -> ToolResult:
        """Close a window by name."""
        try:
            cmd = f'wmctrl -c "{window_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
            if result.returncode == 0:
                return ToolResult(True, f"Closed window: {window_name}")
            return ToolResult(False, "", f"Could not close window '{window_name}'")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def maximize_window(window_name: str) -> ToolResult:
        """Maximize a window."""
        try:
            cmd = f'wmctrl -b add,maximized_vert,maximized_horz -r "{window_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
            if result.returncode == 0:
                return ToolResult(True, f"Maximized window: {window_name}")
            return ToolResult(False, "", f"Could not maximize window '{window_name}'")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── VS Code Operations ────────────────────────────────────
    @staticmethod
    def vscode_open_file(file_path: str, line: int = 1) -> ToolResult:
        """Open file in VS Code at specific line."""
        try:
            file_path = str(Path(file_path).expanduser().absolute())
            if line > 1:
                cmd = f'code -g "{file_path}:{line}"'
            else:
                cmd = f'code "{file_path}"'
            subprocess.Popen(cmd, shell=True)
            return ToolResult(True, f"Opening {file_path}:{line} in VS Code")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def vscode_open_folder(folder_path: str) -> ToolResult:
        """Open folder in VS Code."""
        try:
            folder_path = str(Path(folder_path).expanduser().absolute())
            subprocess.Popen(f'code "{folder_path}"', shell=True)
            return ToolResult(True, f"Opening {folder_path} in VS Code")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def vscode_run_command(command: str) -> ToolResult:
        """Execute VS Code command via CLI."""
        try:
            result = subprocess.run(
                f'code --remote-debugging-port=9222 --command "{command}"',
                shell=True, capture_output=True, text=True, timeout=10
            )
            return ToolResult(True, result.stdout.strip())
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Browser Control ───────────────────────────────────────
    @staticmethod
    def browser_control(action: str, url: str = "", selector: str = "", text: str = "") -> ToolResult:
        """Control web browser operations."""
        try:
            if action == "open":
                import webbrowser
                webbrowser.open(url)
                return ToolResult(True, f"Opened {url}")
            elif action == "search":
                import webbrowser
                search_url = f"https://www.google.com/search?q={text.replace(' ', '+')}"
                webbrowser.open(search_url)
                return ToolResult(True, f"Searched: {text}")
            else:
                return ToolResult(False, "", f"Unknown browser action: {action}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── File Management ──────────────────────────────────────
    @staticmethod
    def list_dir(path: str) -> ToolResult:
        """List directory contents."""
        try:
            p = Path(path).expanduser()
            items = [f"{f.name}{'/' if f.is_dir() else ''}" for f in p.iterdir()]
            return ToolResult(True, "\n".join(sorted(items)))
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def move_file(src: str, dst: str) -> ToolResult:
        """Move or rename file/directory."""
        try:
            s = Path(src).expanduser()
            d = Path(dst).expanduser()
            d.parent.mkdir(parents=True, exist_ok=True)
            s.rename(d)
            return ToolResult(True, f"Moved {src} -> {dst}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def copy_file(src: str, dst: str) -> ToolResult:
        """Copy file or directory."""
        try:
            s = Path(src).expanduser()
            d = Path(dst).expanduser()
            if s.is_dir():
                shutil.copytree(s, d)
            else:
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, d)
            return ToolResult(True, f"Copied {src} -> {dst}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def delete_file(path: str) -> ToolResult:
        """Delete file or directory."""
        try:
            p = Path(path).expanduser()
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
            return ToolResult(True, f"Deleted {path}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── System Information ────────────────────────────────────
    @staticmethod
    def get_system_info() -> ToolResult:
        """Get system information."""
        try:
            info = {}
            # CPU
            import psutil
            info['cpu_percent'] = psutil.cpu_percent(interval=1)
            info['cpu_count'] = psutil.cpu_count()
            # Memory
            mem = psutil.virtual_memory()
            info['memory_total'] = mem.total // (1024**3)  # GB
            info['memory_used'] = mem.used // (1024**3)    # GB
            info['memory_percent'] = mem.percent
            # Disk
            disk = psutil.disk_usage('/')
            info['disk_total'] = disk.total // (1024**3)   # GB
            info['disk_used'] = disk.used // (1024**3)     # GB
            info['disk_percent'] = disk.percent
            # Network
            net = psutil.net_io_counters()
            info['bytes_sent'] = net.bytes_sent // (1024**2)  # MB
            info['bytes_recv'] = net.bytes_recv // (1024**2)  # MB

            output = "\n".join([f"{k}: {v}" for k, v in info.items()])
            return ToolResult(True, output)
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Process Management ───────────────────────────────────
    @staticmethod
    def list_processes() -> ToolResult:
        """List running processes."""
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    info = proc.info
                    processes.append(f"{info['pid']}: {info['name']} (CPU: {info['cpu_percent']:.1f}%, MEM: {info['memory_percent']:.1f}%)")
                except:
                    continue
            return ToolResult(True, "\n".join(processes[:20]))  # Top 20
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def kill_process(pid: int) -> ToolResult:
        """Kill a process by PID."""
        try:
            import psutil
            proc = psutil.Process(pid)
            proc.terminate()
            proc.wait(timeout=5)
            return ToolResult(True, f"Terminated process {pid}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Cyber & Dev ───────────────────────────────────────────
    @staticmethod
    def nmap(target: str, opts: str = "-sV -sC -T4") -> ToolResult:
        """Run an authorized, non-destructive nmap scan.

        The legacy API accepted raw nmap options. For safety, map common option
        strings to a small set of scan modes and execute without shell parsing.
        """
        try:
            from neo_ai import run_nmap_scan

            opts_lower = (opts or "").lower()
            if "-sn" in opts_lower:
                mode = "ping"
            elif "-sv" in opts_lower or "service" in opts_lower:
                mode = "service"
            elif "top" in opts_lower:
                mode = "top"
            else:
                mode = "quick"
            result = run_nmap_scan(target, mode)
            return ToolResult(result.success, result.output, result.error)
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def analyze_code(path: str) -> ToolResult:
        return NEOToolsV2.shell(f"bandit -r '{path}' -ll -q 2>&1 | head -50")

    # ── Terminal & Command Execution ──────────────────────────
    @staticmethod
    def run_in_terminal(command: str, app: str = "gnome-terminal") -> ToolResult:
        """Open terminal and run command."""
        try:
            if app == "gnome-terminal":
                cmd = f'{app} -- bash -c "{command}; read -p \'Press enter to close...\'"'
            elif app == "xterm":
                cmd = f'{app} -e bash -c "{command}; read -p \'Press enter to close...\'"'
            else:
                cmd = f'{app} -- {command}'
            subprocess.Popen(cmd, shell=True)
            return ToolResult(True, f"Command running in {app}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def search_files(pattern: str, directory: str = "~") -> ToolResult:
        """Search for files matching pattern."""
        try:
            directory = str(Path(directory).expanduser())
            result = subprocess.run(
                f'find "{directory}" -type f -name "*{pattern}*" 2>/dev/null | head -20',
                shell=True, capture_output=True, text=True, timeout=10
            )
            return ToolResult(True, result.stdout.strip())
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def find_text_in_files(text: str, directory: str = "~") -> ToolResult:
        """Search for text in files."""
        try:
            directory = str(Path(directory).expanduser())
            result = subprocess.run(
                f'grep -r "{text}" "{directory}" 2>/dev/null | head -20',
                shell=True, capture_output=True, text=True, timeout=10
            )
            return ToolResult(True, result.stdout.strip())
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── System Diagnostics ────────────────────────────────────
    @staticmethod
    def get_network_info() -> ToolResult:
        """Get network information."""
        try:
            result = subprocess.run(
                "ip addr show",
                shell=True, capture_output=True, text=True, timeout=5
            )
            return ToolResult(True, result.stdout.strip())
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def check_port(host: str, port: int) -> ToolResult:
        """Check if port is open."""
        try:
            result = subprocess.run(
                f"timeout 2 bash -c \"echo > /dev/tcp/{host}/{port}\" 2>&1",
                shell=True, capture_output=True, text=True, timeout=5
            )
            is_open = result.returncode == 0
            return ToolResult(is_open, f"Port {port} is {'OPEN' if is_open else 'CLOSED'}")
        except Exception as e:
            return ToolResult(False, "", str(e))

    # ── Git Operations ───────────────────────────────────────
    @staticmethod
    def git_clone(repo_url: str, dest_dir: str) -> ToolResult:
        """Clone a git repository."""
        try:
            dest = str(Path(dest_dir).expanduser())
            result = subprocess.run(
                f'git clone "{repo_url}" "{dest}"',
                shell=True, capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                return ToolResult(True, f"Cloned {repo_url}")
            return ToolResult(False, "", result.stderr)
        except Exception as e:
            return ToolResult(False, "", str(e))

    @staticmethod
    def git_status(repo_path: str) -> ToolResult:
        """Get git status."""
        try:
            repo = str(Path(repo_path).expanduser())
            result = subprocess.run(
                f'cd "{repo}" && git status',
                shell=True, capture_output=True, text=True, timeout=10
            )
            return ToolResult(result.returncode == 0, result.stdout.strip())
        except Exception as e:
            return ToolResult(False, "", str(e))

# ── Dispatcher ────────────────────────────────────────────────
DISPATCH = {
    # Core operations
    "shell":          lambda a: NEOToolsV2.shell(a["command"]),
    "read_file":      lambda a: NEOToolsV2.read_file(a["path"]),
    "write_file":     lambda a: NEOToolsV2.write_file(a["path"], a["content"]),
    
    # System control
    "system_control": lambda a: NEOToolsV2.system_control(a["action"], a.get("value", "")),
    "open_app":       lambda a: NEOToolsV2.open_app(a["app_name"]),
    "press_hotkey":   lambda a: NEOToolsV2.press_hotkey(a["keys"]),
    "type_text":      lambda a: NEOToolsV2.type_text(a["text"]),
    
    # Mouse operations
    "mouse_click":    lambda a: NEOToolsV2.mouse_click(a["x"], a["y"], a.get("button", "left")),
    "mouse_move":     lambda a: NEOToolsV2.mouse_move(a["x"], a["y"], a.get("duration", 0.5)),
    "mouse_drag":     lambda a: NEOToolsV2.mouse_drag(a["x1"], a["y1"], a["x2"], a["y2"], a.get("duration", 0.5)),
    "get_mouse_position": lambda a: NEOToolsV2.get_mouse_position(),
    
    # Window operations
    "list_windows":   lambda a: NEOToolsV2.list_windows(),
    "focus_window":   lambda a: NEOToolsV2.focus_window(a["window_name"]),
    "close_window":   lambda a: NEOToolsV2.close_window(a["window_name"]),
    "maximize_window": lambda a: NEOToolsV2.maximize_window(a["window_name"]),
    
    # VS Code operations
    "vscode_open_file": lambda a: NEOToolsV2.vscode_open_file(a["file_path"], a.get("line", 1)),
    "vscode_open_folder": lambda a: NEOToolsV2.vscode_open_folder(a["folder_path"]),
    "vscode_run_command": lambda a: NEOToolsV2.vscode_run_command(a["command"]),
    
    # Browser control
    "browser_control": lambda a: NEOToolsV2.browser_control(a["action"], a.get("url", ""), a.get("selector", ""), a.get("text", "")),
    
    # File operations
    "list_dir":       lambda a: NEOToolsV2.list_dir(a["path"]),
    "move_file":      lambda a: NEOToolsV2.move_file(a["src"], a["dst"]),
    "copy_file":      lambda a: NEOToolsV2.copy_file(a["src"], a["dst"]),
    "delete_file":    lambda a: NEOToolsV2.delete_file(a["path"]),
    "search_files":   lambda a: NEOToolsV2.search_files(a["pattern"], a.get("directory", "~")),
    "find_text_in_files": lambda a: NEOToolsV2.find_text_in_files(a["text"], a.get("directory", "~")),
    
    # System information
    "get_system_info": lambda a: NEOToolsV2.get_system_info(),
    "list_processes": lambda a: NEOToolsV2.list_processes(),
    "kill_process":   lambda a: NEOToolsV2.kill_process(a["pid"]),
    "get_network_info": lambda a: NEOToolsV2.get_network_info(),
    "check_port":     lambda a: NEOToolsV2.check_port(a["host"], a["port"]),
    
    # Terminal & command execution
    "run_in_terminal": lambda a: NEOToolsV2.run_in_terminal(a["command"], a.get("app", "gnome-terminal")),
    
    # Cyber & dev
    "nmap":           lambda a: NEOToolsV2.nmap(a["target"], a.get("opts", "-sV -sC")),
    "analyze_code":   lambda a: NEOToolsV2.analyze_code(a["path"]),
    
    # Git operations
    "git_clone":      lambda a: NEOToolsV2.git_clone(a["repo_url"], a["dest_dir"]),
    "git_status":     lambda a: NEOToolsV2.git_status(a["repo_path"]),
}

TOOL_SCHEMAS = [
    # Core operations
    {"type":"function","function":{"name":"shell","description":"Run bash command","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}},
    {"type":"function","function":{"name":"read_file","description":"Read file contents","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
    {"type":"function","function":{"name":"write_file","description":"Write content to file","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}}},
    
    # System control
    {"type":"function","function":{"name":"system_control","description":"Control system (vol_up, vol_down, vol_mute, bright_up, bright_down, screenshot)","parameters":{"type":"object","properties":{"action":{"type":"string","enum":["vol_up","vol_down","vol_mute","bright_up","bright_down","screenshot"]}},"required":["action"]}}},
    {"type":"function","function":{"name":"open_app","description":"Open GUI application by name","parameters":{"type":"object","properties":{"app_name":{"type":"string"}},"required":["app_name"]}}},
    {"type":"function","function":{"name":"press_hotkey","description":"Press keyboard hotkey combination (e.g. ctrl+c, alt+tab, ctrl+shift+n)","parameters":{"type":"object","properties":{"keys":{"type":"string"}},"required":["keys"]}}},
    {"type":"function","function":{"name":"type_text","description":"Type text via keyboard input","parameters":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}}},
    
    # Mouse operations
    {"type":"function","function":{"name":"mouse_click","description":"Click mouse at screen position","parameters":{"type":"object","properties":{"x":{"type":"integer"},"y":{"type":"integer"},"button":{"type":"string","enum":["left","right","middle"],"default":"left"}},"required":["x","y"]}}},
    {"type":"function","function":{"name":"mouse_move","description":"Move mouse to screen position","parameters":{"type":"object","properties":{"x":{"type":"integer"},"y":{"type":"integer"},"duration":{"type":"number","default":0.5}},"required":["x","y"]}}},
    {"type":"function","function":{"name":"mouse_drag","description":"Drag mouse from one position to another","parameters":{"type":"object","properties":{"x1":{"type":"integer"},"y1":{"type":"integer"},"x2":{"type":"integer"},"y2":{"type":"integer"},"duration":{"type":"number","default":0.5}},"required":["x1","y1","x2","y2"]}}},
    {"type":"function","function":{"name":"get_mouse_position","description":"Get current mouse position on screen","parameters":{"type":"object","properties":{},"required":[]}}},
    
    # Window operations
    {"type":"function","function":{"name":"list_windows","description":"List all open windows","parameters":{"type":"object","properties":{},"required":[]}}},
    {"type":"function","function":{"name":"focus_window","description":"Focus/activate a window by name","parameters":{"type":"object","properties":{"window_name":{"type":"string"}},"required":["window_name"]}}},
    {"type":"function","function":{"name":"close_window","description":"Close a window by name","parameters":{"type":"object","properties":{"window_name":{"type":"string"}},"required":["window_name"]}}},
    {"type":"function","function":{"name":"maximize_window","description":"Maximize a window by name","parameters":{"type":"object","properties":{"window_name":{"type":"string"}},"required":["window_name"]}}},
    
    # VS Code operations
    {"type":"function","function":{"name":"vscode_open_file","description":"Open file in VS Code at optional line number","parameters":{"type":"object","properties":{"file_path":{"type":"string"},"line":{"type":"integer","default":1}},"required":["file_path"]}}},
    {"type":"function","function":{"name":"vscode_open_folder","description":"Open folder in VS Code","parameters":{"type":"object","properties":{"folder_path":{"type":"string"}},"required":["folder_path"]}}},
    {"type":"function","function":{"name":"vscode_run_command","description":"Execute VS Code command","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}},
    
    # Browser control
    {"type":"function","function":{"name":"browser_control","description":"Control web browser (open URL or search)","parameters":{"type":"object","properties":{"action":{"type":"string","enum":["open","search"]},"url":{"type":"string"},"text":{"type":"string"}},"required":["action"]}}},
    
    # File operations
    {"type":"function","function":{"name":"list_dir","description":"List directory contents","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
    {"type":"function","function":{"name":"move_file","description":"Move or rename file/directory","parameters":{"type":"object","properties":{"src":{"type":"string"},"dst":{"type":"string"}},"required":["src","dst"]}}},
    {"type":"function","function":{"name":"copy_file","description":"Copy file or directory","parameters":{"type":"object","properties":{"src":{"type":"string"},"dst":{"type":"string"}},"required":["src","dst"]}}},
    {"type":"function","function":{"name":"delete_file","description":"Delete file or directory","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
    {"type":"function","function":{"name":"search_files","description":"Search for files matching pattern","parameters":{"type":"object","properties":{"pattern":{"type":"string"},"directory":{"type":"string","default":"~"}},"required":["pattern"]}}},
    {"type":"function","function":{"name":"find_text_in_files","description":"Search for text in files (grep)","parameters":{"type":"object","properties":{"text":{"type":"string"},"directory":{"type":"string","default":"~"}},"required":["text"]}}},
    
    # System information
    {"type":"function","function":{"name":"get_system_info","description":"Get CPU, memory, disk, network information","parameters":{"type":"object","properties":{},"required":[]}}},
    {"type":"function","function":{"name":"list_processes","description":"List running processes with CPU/memory usage","parameters":{"type":"object","properties":{},"required":[]}}},
    {"type":"function","function":{"name":"kill_process","description":"Terminate process by PID","parameters":{"type":"object","properties":{"pid":{"type":"integer"}},"required":["pid"]}}},
    {"type":"function","function":{"name":"get_network_info","description":"Get network interface information","parameters":{"type":"object","properties":{},"required":[]}}},
    {"type":"function","function":{"name":"check_port","description":"Check if port is open on host","parameters":{"type":"object","properties":{"host":{"type":"string"},"port":{"type":"integer"}},"required":["host","port"]}}},
    
    # Terminal execution
    {"type":"function","function":{"name":"run_in_terminal","description":"Run command in terminal window","parameters":{"type":"object","properties":{"command":{"type":"string"},"app":{"type":"string","enum":["gnome-terminal","xterm"],"default":"gnome-terminal"}},"required":["command"]}}},
    
    # Cyber & development
    {"type":"function","function":{"name":"nmap","description":"Network port scanning with nmap","parameters":{"type":"object","properties":{"target":{"type":"string"},"opts":{"type":"string","default":"-sV -sC"}},"required":["target"]}}},
    {"type":"function","function":{"name":"analyze_code","description":"Analyze code for security issues with bandit","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
    
    # Git operations
    {"type":"function","function":{"name":"git_clone","description":"Clone a git repository","parameters":{"type":"object","properties":{"repo_url":{"type":"string"},"dest_dir":{"type":"string"}},"required":["repo_url","dest_dir"]}}},
    {"type":"function","function":{"name":"git_status","description":"Get git repository status","parameters":{"type":"object","properties":{"repo_path":{"type":"string"}},"required":["repo_path"]}}},
]
