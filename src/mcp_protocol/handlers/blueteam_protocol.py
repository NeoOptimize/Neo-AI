"""
Blue Team protocol handler for MCP.
Handles operations related to incident response, SIEM, wazuh, and monitoring.
"""

import logging
from typing import Dict, Any
from ..registry import ProtocolHandler
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(parent_dir)

from .terminal_protocol import handler as terminal_handler

logger = logging.getLogger("mcp_protocol.blueteam")

class BlueTeamProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("blueteam")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing Blue Team command: {command}")
            if command.startswith("wazuh:"):
                # Handle wazuh agent check or commands
                action = command.split(":", 1)[1].strip()
                term_cmd = f"sudo systemctl status wazuh-agent" if action == "status" else action
                return terminal_handler.handle(term_cmd, require_approval, auto_approve)
            else:
                return terminal_handler.handle(command, require_approval, auto_approve)
        except Exception as e:
            logger.error(f"Error processing Blue Team command: {str(e)}")
            result["error"] = str(e)
        return result

handler = BlueTeamProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
