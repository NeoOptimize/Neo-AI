#!/usr/bin/env python3
"""Neo runtime context loader.

Keeps the large ASI Neo document outside the default prompt, then injects a
bounded context block for Neo chat requests.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

DEFAULT_ASI_CONTEXT = "/home/zenthralix/Documents/ASI NEO"
ASI_CONTEXT_PATH = Path(os.getenv("NEO_ASI_CONTEXT", DEFAULT_ASI_CONTEXT)).expanduser()


def _env_bool(name: str, default: bool = True) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _max_chars() -> int:
    try:
        return max(500, int(os.getenv("NEO_CONTEXT_CHARS", "1600")))
    except ValueError:
        return 1600


def context_enabled() -> bool:
    """Return whether Neo ASI runtime context injection is enabled."""
    return _env_bool("NEO_ASI_CONTEXT_ENABLED", True)


def available_contexts() -> Dict[str, str]:
    """Return configured Neo context names and paths."""
    return {"asi": str(ASI_CONTEXT_PATH)}


def context_status() -> Dict[str, bool]:
    """Return whether configured Neo context sources are present."""
    return {"asi": ASI_CONTEXT_PATH.exists()}


def neo_context_status() -> Dict[str, Any]:
    """Return API-safe status for Neo's runtime context."""
    return {
        "mode": "asi",
        "enabled": context_enabled(),
        "source": str(ASI_CONTEXT_PATH),
        "available": context_status(),
        "max_chars": _max_chars(),
    }


def _read_head(path: Path, max_chars: int) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "\n\n[context truncated]"


def build_skill_banner() -> str:
    """Small banner that describes Neo's runtime context pack."""
    state = "available" if ASI_CONTEXT_PATH.exists() else "missing"
    return "\n".join(
        [
            "## Neo ASI Context Pack",
            "Use this bounded context for Neo-level planning, system operation, coding, automation, and lab orchestration.",
            f"- asi: {ASI_CONTEXT_PATH} ({state})",
        ]
    )


def build_runtime_context(task: str = "", max_chars: int | None = None) -> str:
    """Build bounded runtime context from the external ASI Neo document."""
    del task  # Reserved for future context selection without changing callers.
    if not context_enabled() or not ASI_CONTEXT_PATH.exists():
        return ""
    limit = max_chars if max_chars is not None else _max_chars()
    content = _read_head(ASI_CONTEXT_PATH, limit)
    if not content:
        return ""
    return f"{build_skill_banner()}\n\n## Neo ASI Runtime Context\nSource: {ASI_CONTEXT_PATH}\n\n{content}"


def apply_neo_context(base_prompt: str, task: str = "") -> str:
    """Append Neo runtime context to a base system prompt when available."""
    runtime_context = build_runtime_context(task)
    if not runtime_context:
        return base_prompt
    return f"{base_prompt.rstrip()}\n\n{runtime_context}"
