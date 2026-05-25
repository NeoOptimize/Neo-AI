#!/usr/bin/env python3
"""ByteHunter bridge for NEO Core.

Provides lazy loading and safe activation of the external ByteHunter toolkit.
"""

import os
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, Optional
from threading import Lock

BYTEHUNTER_ROOT = Path(os.getenv("BYTEHUNTER_ROOT", "/media/zenthralix/zenthralix-lab1/bytehunter")).expanduser()
BYTEHUNTER_MODULE_PATH = BYTEHUNTER_ROOT.resolve()
BYTEHUNTER_CORE_PATH = BYTEHUNTER_MODULE_PATH / "core"
DEFAULT_BYTEHUNTER_LOG_DIR = Path.home() / ".cache" / "bytehunter" / "logs"

def _configure_bytehunter_logging() -> None:
    """Ensure ByteHunter has a writable log path before importing its core modules."""
    if not BYTEHUNTER_ROOT.exists():
        return

    logs_path = BYTEHUNTER_MODULE_PATH / "logs"
    if not logs_path.exists():
        DEFAULT_BYTEHUNTER_LOG_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("BYTEHUNTER_LOG_DIR", str(DEFAULT_BYTEHUNTER_LOG_DIR))
        return

    try:
        test_file = logs_path / ".write_test"
        test_file.write_text("ok")
        test_file.unlink()
    except Exception:
        DEFAULT_BYTEHUNTER_LOG_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("BYTEHUNTER_LOG_DIR", str(DEFAULT_BYTEHUNTER_LOG_DIR))

_configure_bytehunter_logging()

_bridge_lock = Lock()
_bytehunter = None
_bytehunter_error: Optional[str] = None
_bytehunter_ready = False


class ByteHunterUnavailable(Exception):
    pass


def _load_module_paths() -> None:
    if str(BYTEHUNTER_MODULE_PATH) not in sys.path:
        sys.path.insert(0, str(BYTEHUNTER_MODULE_PATH))
    if str(BYTEHUNTER_CORE_PATH) not in sys.path:
        sys.path.insert(0, str(BYTEHUNTER_CORE_PATH))


def load_bytehunter() -> bool:
    global _bytehunter, _bytehunter_error, _bytehunter_ready
    with _bridge_lock:
        if _bytehunter_ready:
            return True
        if not BYTEHUNTER_ROOT.exists():
            _bytehunter_error = f"ByteHunter root not found: {BYTEHUNTER_ROOT}"
            return False

        _load_module_paths()
        try:
            from core.orchestrator import ByteHunterOrchestrator
            _bytehunter = ByteHunterOrchestrator()
            _bytehunter_ready = True
            _bytehunter_error = None
            return True
        except Exception as exc:
            _bytehunter_error = f"ByteHunter import failed: {exc}\n{traceback.format_exc()}"
            _bytehunter = None
            _bytehunter_ready = False
            return False


def bytehunter_status() -> Dict[str, Any]:
    status = {
        "bytehunter_root": str(BYTEHUNTER_ROOT),
        "available": False,
        "ready": False,
        "error": _bytehunter_error,
    }
    if load_bytehunter():
        status["available"] = True
        status["ready"] = True
        try:
            status["session"] = _bytehunter.session_id
            status["active_model"] = _bytehunter.ollama.model
            status["tools"] = _bytehunter.executor.check_available()
            status["models"] = _bytehunter.ollama.list_models()
            status["findings_count"] = len(_bytehunter.findings)
        except Exception as exc:
            status["ready"] = False
            status["error"] = f"ByteHunter status read failed: {exc}"
    return status


def activate_bytehunter(model: Optional[str] = None) -> Dict[str, Any]:
    if not load_bytehunter():
        raise ByteHunterUnavailable(_bytehunter_error or "Unknown error")
    if model:
        try:
            _bytehunter.ollama.model = model
            _bytehunter.ollama._resolve_model_fallback()
        except Exception:
            raise
    return bytehunter_status()


def ask_bytehunter(query: str) -> str:
    if not load_bytehunter() or _bytehunter is None:
        raise ByteHunterUnavailable(_bytehunter_error or "ByteHunter not loaded")
    return _bytehunter.ask(query)


def plan_bytehunter(objective: str) -> str:
    if not load_bytehunter() or _bytehunter is None:
        raise ByteHunterUnavailable(_bytehunter_error or "ByteHunter not loaded")
    return _bytehunter.ask(f"Generate an autonomous plan to solve this objective: {objective}")


def recon_bytehunter(target: str) -> Dict[str, Any]:
    if not load_bytehunter() or _bytehunter is None:
        raise ByteHunterUnavailable(_bytehunter_error or "ByteHunter not loaded")
    return _bytehunter.run_recon(target)


def webscan_bytehunter(target_url: str) -> Dict[str, Any]:
    if not load_bytehunter() or _bytehunter is None:
        raise ByteHunterUnavailable(_bytehunter_error or "ByteHunter not loaded")
    return _bytehunter.run_web_scan(target_url)


def payload_bytehunter(payload_type: str, target_info: str) -> str:
    if not load_bytehunter() or _bytehunter is None:
        raise ByteHunterUnavailable(_bytehunter_error or "ByteHunter not loaded")
    return _bytehunter.planner.generate_payload(payload_type, target_info)
