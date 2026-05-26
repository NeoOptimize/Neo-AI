#!/usr/bin/env python3
"""
NEO v3.0 — Neural Execution Operator
FastAPI Backend Server
Revolutionary NEO-Like AI Assistant for Zenthralix Lab
"""

import sys
import re
import asyncio
import json
import os
import platform
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
import queue
import threading

import httpx
import psutil
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Inject optional OpenNeo source directory to path when a local checkout exists.
REVOLUTION_DIR = Path(__file__).parent
PROJECT_ROOT = REVOLUTION_DIR.parent
OPENNEO_SRC = Path(os.getenv("OPENNEO_SRC", PROJECT_ROOT / "OpenNeo" / "src")).expanduser()
if OPENNEO_SRC.exists() and str(OPENNEO_SRC) not in sys.path:
    sys.path.insert(0, str(OPENNEO_SRC))

# ── Load MCP Bridge (resilient) ──────────────────────────
mcp_bridge = None
try:
    from mcp_bridge import get_mcp_bridge
    mcp_bridge = get_mcp_bridge(auto_approve=True)
    print("[NEO Core] MCP Bridge loaded.")
except Exception as e:
    print(f"[NEO Core] MCP Bridge unavailable: {e}")

# ── Load Memory (resilient) ──────────────────────────────
neo_memory = None
Experience = None
try:
    from memory import NEOMemory, Experience as _Exp
    Experience = _Exp
    neo_memory = NEOMemory()
    print("[NEO Core] Memory system loaded.")
except Exception as e:
    print(f"[NEO Core] Memory system unavailable: {e}")

# Neo ASI runtime context (resilient).
try:
    from neo_context import apply_neo_context, neo_context_status
except Exception as e:
    print(f"[NEO Core] Neo context unavailable: {e}")

    def apply_neo_context(base_prompt: str, task: str = "") -> str:
        return base_prompt

    def neo_context_status() -> dict:
        return {"enabled": False, "available": {}, "error": "neo_context unavailable"}

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
NEO_PORT    = int(os.getenv("NEO_PORT", "8765"))
# Use lightweight model by default to reduce memory pressure
DEFAULT_MODEL = os.getenv("NEO_DEFAULT_MODEL", "neo-light:latest")
REVOLUTION_DIR = Path(__file__).parent
CHAT_TIMEOUT = float(os.getenv("NEO_CHAT_TIMEOUT", "120"))
OLLAMA_KEEP_ALIVE = os.getenv("NEO_OLLAMA_KEEP_ALIVE", "5m")
OLLAMA_NUM_CTX = int(os.getenv("NEO_OLLAMA_NUM_CTX", "2048"))
NEO_IDENTITY_RESPONSE = (
    "Saya adalah Neo AI (Neural Execution Operator) yang di ciptakan "
    "di zenthralix-lab oleh nol_eight."
)
NEO_ENGLISH_IDENTITY_RESPONSE = (
    "I am NEO (Neural Execution Operator), an elite AI assistant for "
    "the Zenthralix cybersecurity lab."
)
ALLOWED_MODELS = {
    name.strip()
    for name in os.getenv("NEO_ALLOWED_MODELS", "neo-light:latest,neo:latest").split(",")
    if name.strip()
}

# Metrics update frequency (seconds) - increased to reduce CPU load
METRICS_UPDATE_FREQUENCY = float(os.getenv("NEO_METRICS_UPDATE_FREQ", "3.0"))

def load_default_system_prompt() -> str:
    """Load default system prompt from workspace .agent.md file if available."""
    default_prompt = (
        "You are NEO (Neural Execution Operator), an advanced AI assistant for "
        "the Zenthralix cybersecurity lab. If asked 'siapa anda?', answer exactly: "
        f"'{NEO_IDENTITY_RESPONSE}' "
        "You are knowledgeable, precise, and efficient. "
        "Respond concisely but thoroughly."
    )
    try:
        paths_to_check = [
            Path("/home/zenthralix/neo-ai/.agent.md"),
            REVOLUTION_DIR.parent / ".agent.md",
            REVOLUTION_DIR / ".agent.md"
        ]
        for path in paths_to_check:
            if path.exists():
                content = path.read_text()
                parts = content.split("---")
                if len(parts) >= 3:
                    prompt = "---".join(parts[2:]).strip()
                    if prompt:
                        return prompt
                else:
                    return content.strip()
    except Exception:
        pass
    return default_prompt

def get_identity_response(message: str) -> Optional[str]:
    """Return a fixed identity response for direct identity questions."""
    normalized = " ".join(message.lower().replace("?", " ").split())
    indonesian_phrases = {
        "siapa anda",
        "siapa kamu",
        "kamu siapa",
        "anda siapa",
    }
    english_phrases = {
        "who are you",
        "what are you",
    }
    if normalized in indonesian_phrases:
        return NEO_IDENTITY_RESPONSE
    if normalized in english_phrases:
        return NEO_ENGLISH_IDENTITY_RESPONSE
    return None

app = FastAPI(
    title="NEO — Neural Execution Operator",
    description="NEO-Like AI Assistant API",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# Models / Schemas
# ─────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    model: Optional[str] = DEFAULT_MODEL
    system_prompt: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2048
    mode: Optional[str] = None

class CommandRequest(BaseModel):
    command: str
    safe_mode: Optional[bool] = False

# ─────────────────────────────────────────────
# System Metrics with Caching (OPTIMIZED)
# ─────────────────────────────────────────────
_metrics_cache = {"data": None, "time": 0, "ttl": 2.0}

def get_system_metrics() -> dict:
    """
    Collect real-time system metrics with smart caching.
    Non-blocking version - avoids interval-based CPU sampling and sleep.
    """
    now = time.time()
    if (_metrics_cache["data"] is not None and 
        (now - _metrics_cache["time"]) < _metrics_cache["ttl"]):
        return _metrics_cache["data"]
    
    # Non-blocking CPU sampling (no interval parameter)
    cpu_percent  = psutil.cpu_percent(interval=None)  # Non-blocking
    cpu_freq     = psutil.cpu_freq()
    memory       = psutil.virtual_memory()
    disk         = psutil.disk_usage("/")
    net_io       = psutil.net_io_counters()
    boot_time    = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M")

    # Top 5 processes by CPU - lightweight version
    processes = []
    try:
        proc_list = []
        for proc in psutil.process_iter(["pid", "name", "cpu_num"], errors='ignore'):
            try:
                proc_list.append(proc.info)
            except:
                pass
        
        # Sample only - don't iterate all processes every time
        if len(proc_list) > 0:
            for info in proc_list[:5]:
                processes.append({
                    "pid":    info["pid"],
                    "name":   info["name"][:20] if info.get("name") else "?",
                    "cpu":    info.get("cpu_num", 0),
                })
    except Exception:
        pass

    # Network speeds - use cached delta or estimate
    try:
        net_up   = round(net_io.bytes_sent % 1024 / 1024, 1)  # Mock estimate
        net_down = round(net_io.bytes_recv % 1024 / 1024, 1)
    except Exception:
        net_up = net_down = 0.0

    metrics = {
        "timestamp": datetime.now().isoformat(),
        "cpu": {
            "percent":    round(cpu_percent, 1),
            "cores":      psutil.cpu_count(logical=False),
            "threads":    psutil.cpu_count(logical=True),
            "freq_mhz":   round(cpu_freq.current, 0) if cpu_freq else 0,
        },
        "memory": {
            "percent":    round(memory.percent, 1),
            "used_gb":    round(memory.used / (1024**3), 2),
            "total_gb":   round(memory.total / (1024**3), 2),
            "available_gb": round(memory.available / (1024**3), 2),
        },
        "disk": {
            "percent":    round(disk.percent, 1),
            "used_gb":    round(disk.used / (1024**3), 1),
            "total_gb":   round(disk.total / (1024**3), 1),
            "free_gb":    round(disk.free / (1024**3), 1),
        },
        "network": {
            "upload_kbps":   net_up,
            "download_kbps": net_down,
            "bytes_sent":    net_io.bytes_sent,
            "bytes_recv":    net_io.bytes_recv,
        },
        "system": {
            "hostname":  platform.node(),
            "os":        f"{platform.system()} {platform.release()}",
            "arch":      platform.machine(),
            "boot_time": boot_time,
            "uptime_s":  int(time.time() - psutil.boot_time()),
        },
        "processes": processes,
    }
    
    _metrics_cache["data"] = metrics
    _metrics_cache["time"] = now
    return metrics

# ─────────────────────────────────────────────
# Ollama helpers
# ─────────────────────────────────────────────
async def get_ollama_models() -> list[dict]:
    """Fetch available Ollama models."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE}/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {
                        "name":     m["name"],
                        "size_gb":  round(m.get("size", 0) / (1024**3), 2),
                        "modified": m.get("modified_at", ""),
                    }
                    for m in data.get("models", [])
                    if m.get("name") in ALLOWED_MODELS
                ]
    except Exception:
        pass
    return []

async def check_ollama_status() -> dict:
    """Check if Ollama is running."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{OLLAMA_BASE}/api/version")
            if resp.status_code == 200:
                return {"running": True, "version": resp.json().get("version", "unknown")}
    except Exception:
        pass
    return {"running": False, "version": None}

def validate_model_name(model: Optional[str]) -> str:
    """Return an allowed Neo model or raise ValueError."""
    selected = model or DEFAULT_MODEL
    if selected not in ALLOWED_MODELS:
        allowed = ", ".join(sorted(ALLOWED_MODELS))
        raise ValueError(f"Model '{selected}' is not enabled for Neo AI. Allowed models: {allowed}")
    return selected

# ─────────────────────────────────────────────
# Routes — REST
# ─────────────────────────────────────────────
@app.get("/")
async def serve_dashboard():
    """Serve the NEO Dashboard HTML."""
    dashboard_path = REVOLUTION_DIR / "neo_dashboard.html"
    if dashboard_path.exists():
        return FileResponse(str(dashboard_path), media_type="text/html")
    return JSONResponse({"error": "Dashboard not found"}, status_code=404)

@app.get("/health")
async def health_check():
    """Quick health check endpoint."""
    metrics = get_system_metrics()
    ollama = await check_ollama_status()
    return JSONResponse({
        "status": "healthy" if ollama["running"] else "degraded",
        "neo_version": "3.0.0",
        "online": True,
        "cpu_percent": metrics["cpu"]["percent"],
        "memory_percent": metrics["memory"]["percent"],
        "ollama_running": ollama["running"],
        "default_model": DEFAULT_MODEL,
        "timestamp": datetime.now().isoformat(),
    })

@app.get("/api/status")
async def api_status():
    """Full system status: metrics + Ollama."""
    metrics = get_system_metrics()
    ollama  = await check_ollama_status()
    models  = await get_ollama_models() if ollama["running"] else []
    return JSONResponse({
        "neo_version": "3.0.0",
        "online": True,
        "timestamp": datetime.now().isoformat(),
        "metrics":  metrics,
        "ollama":   {**ollama, "models": models, "default_model": DEFAULT_MODEL},
        "neo_context": neo_context_status(),
    })

@app.get("/api/models")
async def api_models():
    """List available Ollama models."""
    ollama  = await check_ollama_status()
    models  = await get_ollama_models() if ollama["running"] else []
    return JSONResponse({
        "ollama_running": ollama["running"],
        "default_model": DEFAULT_MODEL,
        "models": models,
    })

@app.get("/api/neo/context")
async def api_neo_context():
    """Neo runtime context status."""
    return JSONResponse(neo_context_status())

@app.get("/api/metrics")
async def api_metrics():
    """Real-time system metrics only."""
    return JSONResponse(get_system_metrics())

@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """
    Non-streaming chat endpoint.
    Returns full response after completion.
    """
    identity_response = get_identity_response(req.message)
    if identity_response:
        return JSONResponse({
            "success": True,
            "response": identity_response,
            "model": "neo-identity",
            "eval_duration_ms": 0,
            "tokens": len(identity_response.split()),
        })

    ollama_status = await check_ollama_status()
    if not ollama_status["running"]:
        return JSONResponse({"error": "Ollama is not running. Start it with: ollama serve"}, status_code=503)

    try:
        model = validate_model_name(req.model)
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)

    sys_prompt = apply_neo_context(req.system_prompt or load_default_system_prompt(), req.message)

    payload = {
        "model":  model,
        "prompt": req.message,
        "system": sys_prompt,
        "stream": False,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {
            "temperature":  req.temperature,
            "num_predict":  req.max_tokens,
            "num_ctx": OLLAMA_NUM_CTX,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=CHAT_TIMEOUT) as client:
            resp = await client.post(f"{OLLAMA_BASE}/api/generate", json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return JSONResponse({
                    "success": True,
                    "response": data.get("response", ""),
                    "model": model,
                    "eval_duration_ms": round(data.get("eval_duration", 0) / 1e6, 0),
                    "tokens": data.get("eval_count", 0),
                })
            return JSONResponse({"error": f"Ollama error: {resp.status_code}"}, status_code=500)
    except httpx.TimeoutException:
        return JSONResponse({"error": "Request timeout — model may be loading"}, status_code=504)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

# Safe commands allowed in safe_mode
SAFE_COMMANDS = {
    "uptime", "date", "whoami", "hostname", "uname", "df", "free",
    "top", "ps", "ls", "pwd", "cat", "echo", "which", "env",
    "ip", "ss", "netstat", "ping", "dig", "nslookup",
    "systemctl status", "journalctl", "lscpu", "lsmem", "lspci",
}

@app.post("/api/system/command")
async def api_system_command(req: CommandRequest):
    """Execute a shell command (safe_mode restricts dangerous ops)."""
    cmd = req.command.strip()

    if req.safe_mode:
        allowed = any(cmd.startswith(s) for s in SAFE_COMMANDS)
        if not allowed:
            return JSONResponse({
                "error": f"Command '{cmd}' blocked in safe mode",
                "allowed_prefixes": list(SAFE_COMMANDS),
            }, status_code=403)

    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=10
        )
        return JSONResponse({
            "stdout":    result.stdout[:4096],
            "stderr":    result.stderr[:1024],
            "returncode": result.returncode,
            "command":   cmd,
        })
    except subprocess.TimeoutExpired:
        return JSONResponse({"error": "Command timed out"}, status_code=408)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

# ─────────────────────────────────────────────
# WebSocket — Streaming Chat
# ─────────────────────────────────────────────
async def run_agent_loop(websocket: WebSocket, message: str, model: str, system_prompt: str):
    """
    Runs the autonomous agent execution loop over WebSocket using NEO AI Orchestrator.
    """
    # Import NEO core components
    try:
        from openneo.engine.ollama import OllamaEngine
        from openneo.agents.orchestrator import OrchestratorAgent
        from openneo.core.events import EventBus, EventType
        from openneo.tools.shell_exec import ShellExecTool
        from openneo.tools.audio_tool import AudioTranscribeTool
        from openneo.tools.text_to_speech import TextToSpeechTool
        from openneo.tools.web_search import WebSearchTool
        from openneo.tools.browser import BrowserNavigateTool, BrowserClickTool, BrowserTypeTool, BrowserScreenshotTool, BrowserExtractTool
        from openneo.tools.file_read import FileReadTool
        from openneo.tools.file_write import FileWriteTool
        from openneo.tools.memory_manage import MemoryManageTool
        from openneo.tools.skill_manage import SkillManageTool
        from openneo.tools.repl import ReplTool
    except ImportError as e:
        await websocket.send_json({"type": "error", "content": f"NEO components unavailable: {str(e)}"})
        return

    await websocket.send_json({"type": "start", "model": model})
    
    bus = EventBus()
    q = queue.Queue()
    
    def on_event(event):
        q.put(event)
        
    bus.subscribe(EventType.TOOL_CALL_START, on_event)
    bus.subscribe(EventType.TOOL_CALL_END, on_event)
    bus.subscribe(EventType.INFERENCE_START, on_event)
    
    engine = OllamaEngine(host=OLLAMA_BASE)
    tools = [
        ShellExecTool(), 
        AudioTranscribeTool(),
        TextToSpeechTool(),
        WebSearchTool(),
        BrowserNavigateTool(),
        BrowserClickTool(),
        BrowserTypeTool(),
        BrowserScreenshotTool(),
        BrowserExtractTool(),
        FileReadTool(),
        FileWriteTool(),
        MemoryManageTool(),
        SkillManageTool(),
        ReplTool()
    ]
    
    agent = OrchestratorAgent(
        engine=engine,
        model=model,
        tools=tools,
        bus=bus,
        system_prompt=system_prompt,
    )
    
    loop = asyncio.get_event_loop()
    
    def _run():
        try:
            return agent.run(message)
        except Exception as e:
            return str(e)
        finally:
            q.put(None)
            
    future = loop.run_in_executor(None, _run)
    
    while True:
        try:
            event = await loop.run_in_executor(None, q.get, True, 0.1)
            if event is None:
                break
            
            if event.event_type == EventType.TOOL_CALL_START:
                tc = event.data.get("tool_call")
                if tc:
                    await websocket.send_json({
                        "type": "status",
                        "content": f"Executing: {tc.name}"
                    })
            elif event.event_type == EventType.TOOL_CALL_END:
                tr = event.data.get("result")
                tc = event.data.get("tool_call")
                if tr and tc:
                    cmd_args = str(tc.arguments)
                    out_str = str(tr.content)
                    await websocket.send_json({
                        "type": "tool_output",
                        "protocol": tc.name,
                        "command": cmd_args,
                        "output": out_str[:8000]
                    })
                    
                    if neo_memory and Experience:
                        try:
                            exp = Experience(
                                task_id=f"task_{int(time.time())}",
                                inp=message[:500],
                                action=f"<{tc.name}>{cmd_args}</{tc.name}>",
                                result=out_str[:2000],
                                reward=1.0 if "error" not in out_str.lower() else 0.0,
                                lesson=f"Executed {tc.name}."
                            )
                            neo_memory.store(exp)
                        except Exception:
                            pass
            elif event.event_type == EventType.INFERENCE_START:
                await websocket.send_json({
                    "type": "status",
                    "content": "Thinking..."
                })
                            
        except queue.Empty:
            if future.done():
                break
            continue
            
    try:
        result = await future
        content = result.content if hasattr(result, 'content') else str(result)
        await websocket.send_json({"type": "token", "content": content})
    except Exception as e:
        await websocket.send_json({"type": "error", "content": str(e)})
        
    await websocket.send_json({"type": "done"})

async def run_direct_chat_loop(websocket: WebSocket, message: str, model: str, system_prompt: str):
    """Stream an Ollama response directly to the dashboard."""
    try:
        model = validate_model_name(model)
    except ValueError as e:
        await websocket.send_json({"type": "error", "content": str(e)})
        return

    await websocket.send_json({"type": "start", "model": model})
    identity_response = get_identity_response(message)
    if identity_response:
        await websocket.send_json({"type": "status", "content": "Neo identity"})
        await websocket.send_json({"type": "token", "content": identity_response})
        await websocket.send_json({"type": "done", "eval_count": len(identity_response.split())})
        return

    ollama_status = await check_ollama_status()
    if not ollama_status["running"]:
        await websocket.send_json({"type": "error", "content": "Ollama is not running. Start it with: ollama serve"})
        return

    await websocket.send_json({"type": "status", "content": f"Using {model}"})

    payload = {
        "model": model,
        "prompt": message,
        "system": system_prompt,
        "stream": True,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {
            "temperature": 0.7,
            "num_predict": 2048,
            "num_ctx": OLLAMA_NUM_CTX,
        },
    }

    eval_count = 0
    try:
        async with httpx.AsyncClient(timeout=CHAT_TIMEOUT) as client:
            async with client.stream("POST", f"{OLLAMA_BASE}/api/generate", json=payload) as resp:
                if resp.status_code != 200:
                    detail = await resp.aread()
                    await websocket.send_json({
                        "type": "error",
                        "content": f"Ollama error {resp.status_code}: {detail.decode(errors='replace')[:400]}",
                    })
                    return

                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    token = chunk.get("response", "")
                    if token:
                        await websocket.send_json({"type": "token", "content": token})
                    if chunk.get("done"):
                        eval_count = chunk.get("eval_count", 0) or 0
                        break
    except httpx.TimeoutException:
        await websocket.send_json({"type": "error", "content": "Request timeout - model may still be loading"})
        return
    except Exception as e:
        await websocket.send_json({"type": "error", "content": str(e)})
        return

    await websocket.send_json({"type": "done", "eval_count": eval_count})

@app.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket):
    """
    WebSocket endpoint for streaming chat with autonomous execution loop.
    """
    await websocket.accept()
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "content": "Invalid JSON"})
                continue

            message       = data.get("message", "")
            model         = data.get("model", DEFAULT_MODEL)
            system_prompt = apply_neo_context(data.get("system_prompt") or load_default_system_prompt(), message)
            mode          = (data.get("mode") or "chat").lower()

            if not message:
                await websocket.send_json({"type": "error", "content": "Empty message"})
                continue

            try:
                model = validate_model_name(model)
            except ValueError as e:
                await websocket.send_json({"type": "error", "content": str(e)})
                continue

            if mode == "agent":
                await run_agent_loop(websocket, message, model, system_prompt)
            else:
                await run_direct_chat_loop(websocket, message, model, system_prompt)

    except WebSocketDisconnect:
        pass

# ─────────────────────────────────────────────
# WebSocket — Real-time System Monitor (OPTIMIZED)
# ─────────────────────────────────────────────
@app.websocket("/ws/monitor")
async def ws_monitor(websocket: WebSocket):
    """
    Streams system metrics with smart caching and reduced frequency.
    Sends initial message immediately, then every 3 seconds.
    """
    await websocket.accept()
    try:
        # Send first message immediately
        metrics = get_system_metrics()
        await websocket.send_json(metrics)
        
        last_send = time.time()
        while True:
            await asyncio.sleep(0.5)
            now = time.time()
            if now - last_send >= 3.0:
                metrics = get_system_metrics()
                await websocket.send_json(metrics)
                last_send = now
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"error": str(e)})
        except:
            pass

# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("NEO v3.0 -- Neural Execution Operator -- Server Running")
    print(f"Dashboard: http://localhost:{NEO_PORT}")
    print(f"API Docs:  http://localhost:{NEO_PORT}/docs")
    print(f"WebSocket: ws://localhost:{NEO_PORT}/ws/chat")
    uvicorn.run(
        "neo_server:app",
        host="0.0.0.0",
        port=NEO_PORT,
        reload=False,
        log_level="warning",
    )
