"""
Coding protocol handler for MCP.
Handles operations related to coding like linting, git, etc.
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

logger = logging.getLogger("mcp_protocol.coding")

class CodingProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("coding")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing coding command: {command}")
            if command.startswith("vscode:"):
                file_path = command.split(":", 1)[1].strip()
                res = NEOToolsV2.vscode_open_file(file_path)
                result["executed"] = res.success
                result["output"] = res.output or res.error
                return result
            else:
                # Default to terminal execution for git, make, python etc.
                return terminal_handler.handle(command, require_approval, auto_approve)
        except Exception as e:
            logger.error(f"Error processing coding command: {str(e)}")
            result["error"] = str(e)
        return result

handler = CodingProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
