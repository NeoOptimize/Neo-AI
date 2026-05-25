#!/usr/bin/env python3
"""NEO Tools — all actions the agent can perform."""

import os
import json
import subprocess
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional

import psutil

from config import Config

config = Config()


# ─────────────────────────────────────────────
# Result type
# ─────────────────────────────────────────────
@dataclass
class ToolResult:
    success: bool
    output:  str
    error:   Optional[str] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self))


# ─────────────────────────────────────────────
# Safety helpers
# ─────────────────────────────────────────────
def _is_dangerous(cmd: str) -> bool:
    lower = cmd.lower()
    return any(p in lower for p in config.DANGEROUS_PATTERNS)

def _needs_confirm(cmd: str) -> bool:
    lower = cmd.lower()
    return any(p in lower for p in config.CONFIRM_PATTERNS)


# ─────────────────────────────────────────────
# Shell
# ─────────────────────────────────────────────
def execute_shell(command: str) -> ToolResult:
    """Run a shell command. Blocks dangerous commands; prompts for sudo."""
    if _is_dangerous(command):
        return ToolResult(False, "", f"⛔ Perintah diblokir: '{command}'")

    if _needs_confirm(command):
        print(f"\n⚠️  KONFIRMASI DIPERLUKAN:\n   {command}")
        ans = input("Jalankan? (y/N): ").strip().lower()
        if ans != "y":
            return ToolResult(False, "", "Dibatalkan oleh user.")

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True,
            text=True, timeout=30, executable="/bin/bash"
        )
        out = (result.stdout + result.stderr).strip()
        return ToolResult(result.returncode == 0, out or "(no output)")
    except subprocess.TimeoutExpired:
        return ToolResult(False, "", "Timeout setelah 30 detik.")
    except Exception as e:
        return ToolResult(False, "", str(e))


# ─────────────────────────────────────────────
# File I/O
# ─────────────────────────────────────────────
def read_file(path: str) -> ToolResult:
    try:
        content = Path(path).expanduser().read_text(encoding="utf-8")
        return ToolResult(True, content[:6000])          # cap at 6 KB
    except Exception as e:
        return ToolResult(False, "", str(e))


def write_file(path: str, content: str) -> ToolResult:
    try:
        p = Path(path).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return ToolResult(True, f"✅ File ditulis: {p}")
    except Exception as e:
        return ToolResult(False, "", str(e))


def list_dir(path: str = ".") -> ToolResult:
    try:
        items = sorted(os.listdir(Path(path).expanduser()))
        return ToolResult(True, "\n".join(items) if items else "(kosong)")
    except Exception as e:
        return ToolResult(False, "", str(e))


# ─────────────────────────────────────────────
# VS Code
# ─────────────────────────────────────────────
def vscode_open(project_path: str = ".") -> ToolResult:
    return execute_shell(f"code '{project_path}'")


def vscode_task(task: str, project_path: str = ".") -> ToolResult:
    return execute_shell(f"code --no-sandbox -r '{project_path}' --run-task '{task}'")


# ─────────────────────────────────────────────
# Browser
# ─────────────────────────────────────────────
def open_browser(url: str) -> ToolResult:
    return execute_shell(f"xdg-open '{url}'")


# ─────────────────────────────────────────────
# System
# ─────────────────────────────────────────────
def system_info() -> ToolResult:
    mem  = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    info = {
        "cpu_count":    os.cpu_count(),
        "cpu_percent":  psutil.cpu_percent(interval=1),
        "ram_total_gb": round(mem.total / 1e9, 2),
        "ram_used_pct": mem.percent,
        "disk_total_gb":round(disk.total / 1e9, 2),
        "disk_used_pct":round(disk.percent, 1),
    }
    return ToolResult(True, json.dumps(info, indent=2))


def set_volume(level: int) -> ToolResult:
    level = max(0, min(100, level))
    return execute_shell(f"pactl set-sink-volume @DEFAULT_SINK@ {level}%")


# ─────────────────────────────────────────────
# Dispatcher
# ─────────────────────────────────────────────
TOOL_MAP = {
    "execute_shell": lambda a: execute_shell(a["command"]),
    "read_file":     lambda a: read_file(a["path"]),
    "write_file":    lambda a: write_file(a["path"], a["content"]),
    "list_dir":      lambda a: list_dir(a.get("path", ".")),
    "vscode_open":   lambda a: vscode_open(a.get("project_path", ".")),
    "vscode_task":   lambda a: vscode_task(a["task"], a.get("project_path", ".")),
    "open_browser":  lambda a: open_browser(a["url"]),
    "system_info":   lambda a: system_info(),
    "set_volume":    lambda a: set_volume(int(a["level"])),
}


def dispatch(func_name: str, args: dict) -> ToolResult:
    if func_name not in TOOL_MAP:
        return ToolResult(False, "", f"Tool '{func_name}' tidak dikenal.")
    try:
        return TOOL_MAP[func_name](args)
    except Exception as e:
        return ToolResult(False, "", f"Tool error: {e}")


# ─────────────────────────────────────────────
# OpenAI-compatible tool schemas
# ─────────────────────────────────────────────
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "execute_shell",
            "description": "Jalankan perintah terminal Linux",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Baca isi file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Tulis konten ke file (buat baru atau overwrite)",
            "parameters": {
                "type": "object",
                "properties": {
                    "path":    {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_dir",
            "description": "List isi direktori",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "default": "."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "vscode_open",
            "description": "Buka folder/project di VS Code",
            "parameters": {
                "type": "object",
                "properties": {
                    "project_path": {"type": "string", "default": "."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_browser",
            "description": "Buka URL di browser default",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "system_info",
            "description": "Ambil info CPU, RAM, dan disk",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_volume",
            "description": "Set volume speaker (0-100)",
            "parameters": {
                "type": "object",
                "properties": {
                    "level": {"type": "integer", "minimum": 0, "maximum": 100}
                },
                "required": ["level"]
            }
        }
    },
]
