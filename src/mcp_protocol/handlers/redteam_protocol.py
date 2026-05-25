"""
Red Team protocol handler for MCP.
Handles operations related to penetration testing, nmap, exploit execution.
"""

import logging
import shlex
from typing import Dict, Any
from ..registry import ProtocolHandler
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(parent_dir)

from .terminal_protocol import handler as terminal_handler
from neo_ai import run_nmap_scan
from src.approval_handler import ApprovalHandler

logger = logging.getLogger("mcp_protocol.redteam")

class RedTeamProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("redteam")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing Red Team command: {command}")
            if command.startswith("nmap:"):
                raw = command.split(":", 1)[1].strip()
                parts = shlex.split(raw)
                target = parts[0] if parts else "localhost"
                mode = parts[1] if len(parts) > 1 else "quick"
                approved, _ = ApprovalHandler(require_approval, auto_approve).request_approval(
                    f"authorized nmap {mode} {target}"
                )
                result["approved"] = approved
                if not approved:
                    result["output"] = "Nmap scan denied."
                    return result
                res = run_nmap_scan(target, mode)
                result["executed"] = res.success
                result["output"] = res.output or res.error
                return result
            else:
                return terminal_handler.handle(command, require_approval, auto_approve)
        except Exception as e:
            logger.error(f"Error processing Red Team command: {str(e)}")
            result["error"] = str(e)
        return result

handler = RedTeamProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
