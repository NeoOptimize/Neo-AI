"""
Software Engineering protocol handler for MCP.
Handles operations related to architecture, refactoring, bandit code analysis.
"""

import logging
from typing import Dict, Any
from ..registry import ProtocolHandler
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(parent_dir)

from .terminal_protocol import handler as terminal_handler
from tools_v2 import NEOToolsV2

logger = logging.getLogger("mcp_protocol.swe")

class SWEProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("swe")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing SWE command: {command}")
            if command.startswith("analyze:"):
                path = command.split(":", 1)[1].strip()
                res = NEOToolsV2.analyze_code(path)
                result["executed"] = res.success
                result["output"] = res.output or res.error
                return result
            else:
                return terminal_handler.handle(command, require_approval, auto_approve)
        except Exception as e:
            logger.error(f"Error processing SWE command: {str(e)}")
            result["error"] = str(e)
        return result

handler = SWEProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
