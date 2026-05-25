"""
Computer operation protocol handler for MCP.
Handles operations related to system control, mouse, keyboard, windows.
"""

import logging
from typing import Dict, Any
from ..registry import ProtocolHandler
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(parent_dir)

from tools_v2 import NEOToolsV2

logger = logging.getLogger("mcp_protocol.computer")

class ComputerProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("computer")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing computer command: {command}")
            parts = command.split(":", 1)
            action = parts[0].strip()
            args = parts[1].strip() if len(parts) > 1 else ""

            res = None
            if action in ["vol_up", "vol_down", "vol_mute", "bright_up", "bright_down", "screenshot"]:
                res = NEOToolsV2.system_control(action)
            elif action == "open_app":
                res = NEOToolsV2.open_app(args)
            elif action == "type":
                res = NEOToolsV2.type_text(args)
            elif action == "hotkey":
                res = NEOToolsV2.press_hotkey(args)
            else:
                result["error"] = f"Unknown computer action: {action}"
                return result

            result["executed"] = res.success
            result["output"] = res.output or res.error
        except Exception as e:
            logger.error(f"Error processing computer command: {str(e)}")
            result["error"] = str(e)
        return result

handler = ComputerProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
