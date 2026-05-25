"""
Machine Learning protocol handler for MCP.
Handles operations related to model execution, ollama, data science scripts.
"""

import logging
from typing import Dict, Any
from ..registry import ProtocolHandler
import sys
import os

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(parent_dir)

from .terminal_protocol import handler as terminal_handler

logger = logging.getLogger("mcp_protocol.ml")

class MLProtocolHandler(ProtocolHandler):
    def __init__(self):
        super().__init__("ml")

    def handle(self, command: str, require_approval: bool, auto_approve: bool) -> Dict[str, Any]:
        result = {"command": command, "executed": False, "output": ""}
        try:
            logger.debug(f"Processing ML command: {command}")
            if command.startswith("ollama:"):
                # Handle ollama commands like 'ollama:run qwen2.5:14b'
                action = command.split(":", 1)[1].strip()
                term_cmd = f"ollama {action}"
                return terminal_handler.handle(term_cmd, require_approval, auto_approve)
            else:
                return terminal_handler.handle(command, require_approval, auto_approve)
        except Exception as e:
            logger.error(f"Error processing ML command: {str(e)}")
            result["error"] = str(e)
        return result

handler = MLProtocolHandler()

def register():
    from .. import mcp
    mcp.registry.register_handler(handler)
