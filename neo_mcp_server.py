#!/usr/bin/env python3
"""Minimal stdio MCP server for Neo local tools.

It implements the JSON-RPC methods most MCP clients need for basic tool calls:
`initialize`, `tools/list`, and `tools/call`.
"""

from __future__ import annotations

import json
import io
import importlib.util
import contextlib
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

from neo_ai import (
    authorize_target,
    init_db,
    pentest_preflight,
    run_nmap_scan,
    run_self_test,
)


ROOT = Path(__file__).resolve().parent


def respond(request_id: Any, result: Any = None, error: Any = None) -> None:
    payload: Dict[str, Any] = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        payload["error"] = error
    else:
        payload["result"] = result
    print(json.dumps(payload), flush=True)


def tool_schema() -> List[Dict[str, Any]]:
    return [
        {
            "name": "neo_self_test",
            "description": "Run Neo local startup checks.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "skill_route",
            "description": "Return relevant .ai/skills files for a task.",
            "inputSchema": {
                "type": "object",
                "properties": {"query": {"type": "string"}, "limit": {"type": "integer", "default": 6}},
                "required": ["query"],
            },
        },
        {
            "name": "pentest_preflight",
            "description": "Check if a target is valid and authorized for non-destructive recon.",
            "inputSchema": {
                "type": "object",
                "properties": {"target": {"type": "string"}},
                "required": ["target"],
            },
        },
        {
            "name": "pentest_authorize_target",
            "description": "Mark an external target as explicitly authorized by the user.",
            "inputSchema": {
                "type": "object",
                "properties": {"target": {"type": "string"}, "note": {"type": "string", "default": "mcp-authorized"}},
                "required": ["target"],
            },
        },
        {
            "name": "pentest_scan",
            "description": "Run an approved, non-destructive nmap scan against an authorized target.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "target": {"type": "string"},
                    "mode": {"type": "string", "enum": ["ping", "quick", "top", "service"], "default": "quick"},
                    "approved": {"type": "boolean", "description": "Must be true after user approval."},
                },
                "required": ["target", "approved"],
            },
        },
        {
            "name": "labctl_status",
            "description": "Run labctl status if labctl exists.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "labctl_validate",
            "description": "Run labctl validate if labctl exists.",
            "inputSchema": {"type": "object", "properties": {}},
        },
    ]


def content(text: str) -> Dict[str, Any]:
    return {"content": [{"type": "text", "text": text}]}


def call_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    init_db()

    if name == "neo_self_test":
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = run_self_test()
        return content(f"{buffer.getvalue().strip()}\nexit_code={code}")

    if name == "skill_route":
        script = ROOT / ".ai" / "scripts" / "skill_router.py"
        spec = importlib.util.spec_from_file_location("neo_skill_router", script)
        if not spec or not spec.loader:
            raise RuntimeError("Could not load skill router")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        route = module.route
        matches = route(str(args["query"]), int(args.get("limit", 6)))
        return content(json.dumps(matches, indent=2))

    if name == "pentest_preflight":
        result = pentest_preflight(str(args["target"]))
        return content(result.output or result.error)

    if name == "pentest_authorize_target":
        target = authorize_target(str(args["target"]), str(args.get("note", "mcp-authorized")))
        return content(f"Authorized: {target}")

    if name == "pentest_scan":
        if not bool(args.get("approved")):
            return content("Denied: set approved=true only after explicit user approval.")
        result = run_nmap_scan(str(args["target"]), str(args.get("mode", "quick")))
        return content(result.output or result.error)

    if name in {"labctl_status", "labctl_validate"}:
        if not shutil.which("labctl"):
            return content("labctl not found in PATH")
        subcommand = "status" if name == "labctl_status" else "validate"
        proc = subprocess.run(["labctl", subcommand], capture_output=True, text=True, timeout=120, check=False)
        return content((proc.stdout + proc.stderr).strip())

    raise ValueError(f"Unknown tool: {name}")


def dispatch(message: Dict[str, Any]) -> None:
    method = message.get("method")
    request_id = message.get("id")
    params = message.get("params") or {}

    try:
        if method == "initialize":
            respond(
                request_id,
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "neo-local", "version": "0.1.0"},
                },
            )
            return
        if method == "tools/list":
            respond(request_id, {"tools": tool_schema()})
            return
        if method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            respond(request_id, call_tool(name, args))
            return
        if method and method.startswith("notifications/"):
            return
        respond(request_id, error={"code": -32601, "message": f"Method not found: {method}"})
    except Exception as exc:
        respond(request_id, error={"code": -32000, "message": str(exc)})


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            dispatch(json.loads(line))
        except Exception as exc:
            respond(None, error={"code": -32700, "message": str(exc)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
