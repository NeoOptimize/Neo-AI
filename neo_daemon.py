#!/usr/bin/env python3
"""
NEO 24/7 Daemon Wrapper
Keeps neo_v2.py alive with auto-restart, logging, and health checks.
"""
import subprocess
import time
import logging
import sys
import signal
import os
from pathlib import Path
from datetime import datetime

# ── Config ────────────────────────────────────────────────────
NEO_DIR    = Path.home() / "neo-ai"
VENV_PY    = Path.home() / "neo-ai/venv" / "bin" / "python3"
LOG_DIR    = Path.home() / ".neo" / "logs"
LOG_FILE   = LOG_DIR / "neo_daemon.log"
PID_FILE   = Path.home() / ".neo" / "neo.pid"

RESTART_DELAY  = 5    # seconds between restarts
MAX_RESTARTS   = 10   # per hour before giving up
HEALTH_CHECK   = 60   # seconds between Ollama health checks

LOG_DIR.mkdir(parents=True, exist_ok=True)

# ── Logging ───────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ]
)
log = logging.getLogger("neo.daemon")

# ── State ─────────────────────────────────────────────────────
_running  = True
_proc     = None
_restarts = []   # timestamps of restarts in last hour


def handle_signal(sig, frame):
    global _running
    log.info(f"Signal {sig} received — shutting down NEO daemon.")
    _running = False
    if _proc and _proc.poll() is None:
        _proc.terminate()
    sys.exit(0)


signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT,  handle_signal)


# ── Ollama health check ───────────────────────────────────────
def ollama_healthy() -> bool:
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5)
        return True
    except Exception:
        return False


def wait_for_ollama(timeout=120):
    log.info("Waiting for Ollama to be ready...")
    deadline = time.time() + timeout
    while time.time() < deadline:
        if ollama_healthy():
            log.info("✅ Ollama is ready.")
            return True
        time.sleep(3)
    log.error("❌ Ollama did not start within timeout.")
    return False


# ── Write PID ─────────────────────────────────────────────────
def write_pid():
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()))


# ── Main loop ─────────────────────────────────────────────────
def run_daemon():
    global _proc, _restarts

    write_pid()
    log.info("═" * 56)
    log.info("  NEO 24/7 Daemon started")
    log.info(f"  NEO dir : {NEO_DIR}")
    log.info(f"  Log     : {LOG_FILE}")
    log.info("═" * 56)

    if not wait_for_ollama():
        log.warning("Continuing anyway — Ollama may start later.")

    while _running:
        # Prune restarts older than 1 hour
        now = time.time()
        _restarts = [t for t in _restarts if now - t < 3600]

        if len(_restarts) >= MAX_RESTARTS:
            log.error(f"Too many restarts ({MAX_RESTARTS}) in last hour. Stopping.")
            break

        log.info(f"🚀 Starting NEO (restart #{len(_restarts)})...")

        cmd = [
            str(VENV_PY),
            str(NEO_DIR / "neo_v2.py"),
            "--text",           # text-only mode (no mic needed for daemon)
            "--domain", "general",
        ]

        try:
            _proc = subprocess.Popen(
                cmd,
                cwd=str(NEO_DIR),
                stdin=subprocess.DEVNULL,   # no stdin in daemon mode
                stdout=open(LOG_FILE, "a"),
                stderr=subprocess.STDOUT,
            )
            _restarts.append(time.time())
            log.info(f"NEO PID: {_proc.pid}")

            # Wait for process to exit
            _proc.wait()
            exit_code = _proc.returncode

        except FileNotFoundError as e:
            log.error(f"Could not start NEO: {e}")
            exit_code = -1
        except Exception as e:
            log.error(f"Unexpected error: {e}")
            exit_code = -1

        if not _running:
            break

        log.warning(f"NEO exited (code={exit_code}). Restarting in {RESTART_DELAY}s...")
        time.sleep(RESTART_DELAY)

    log.info("NEO daemon stopped.")
    PID_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    run_daemon()
