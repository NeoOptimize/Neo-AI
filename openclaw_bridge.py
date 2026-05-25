#!/usr/bin/env python3
"""
NEO AI ↔ OpenClaw Bridge
Converts between OpenClaw gateway protocol and NEO AI daemon
Enables OpenClaw-like functionality with NEO AI backend
"""

import json
import socket
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OpenClaw Bridge")

class OpenClawBridge:
    def __init__(self, gateway_port: int = 18789, neo_socket: str = None):
        self.gateway_port = gateway_port
        self.neo_socket = neo_socket or str(Path.home() / ".neo" / "neo_ai.sock")
        self.config_path = Path.home() / ".openclaw" / "config.json"
        self.load_config()
    
    def load_config(self):
        """Load OpenClaw configuration"""
        if self.config_path.exists():
            with open(self.config_path) as f:
                self.config = json.load(f)
            logger.info(f"✅ Loaded OpenClaw config from {self.config_path}")
        else:
            logger.warning(f"⚠️  No config at {self.config_path}")
            self.config = {}
    
    async def send_to_neo(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to NEO AI daemon via Unix socket"""
        try:
            reader, writer = await asyncio.open_unix_connection(self.neo_socket)
            
            # Send command as JSON
            writer.write(json.dumps(command).encode() + b'\n')
            await writer.drain()
            
            # Read response
            data = await asyncio.wait_for(reader.read(8192), timeout=5.0)
            response = json.loads(data.decode())
            
            writer.close()
            await writer.wait_closed()
            
            return response
        except Exception as e:
            logger.error(f"❌ Error communicating with NEO: {e}")
            return {"success": False, "error": str(e)}
    
    async def handle_gateway_command(self, message: str) -> Dict[str, Any]:
        """Convert OpenClaw gateway message to NEO command"""
        try:
            msg = json.loads(message)
            
            # Map OpenClaw commands to NEO commands
            command_map = {
                "chat": {"action": "chat"},
                "voice": {"action": "voice"},
                "tool": {"action": "tool"},
                "system": {"action": "system"},
                "agent": {"action": "chat"}  # OpenClaw agent -> NEO chat
            }
            
            cmd_type = msg.get("type", "chat")
            neo_cmd = command_map.get(cmd_type, {"action": "chat"})
            
            # Merge OpenClaw command into NEO command
            neo_cmd.update(msg)
            neo_cmd["source"] = "openclaw"
            
            # Send to NEO and get response
            response = await self.send_to_neo(neo_cmd)
            
            return response
        except json.JSONDecodeError as e:
            return {"success": False, "error": f"Invalid JSON: {e}"}
    
    async def start_gateway_server(self):
        """Start OpenClaw-compatible gateway server"""
        logger.info(f"🚀 Starting OpenClaw gateway on port {self.gateway_port}...")
        
        async def handle_client(reader, writer):
            try:
                while True:
                    data = await reader.read(1024)
                    if not data:
                        break
                    
                    message = data.decode().strip()
                    logger.info(f"📨 Received: {message[:100]}")
                    
                    # Process command
                    response = await self.handle_gateway_command(message)
                    
                    # Send response
                    response_json = json.dumps(response) + '\n'
                    writer.write(response_json.encode())
                    await writer.drain()
            except Exception as e:
                logger.error(f"❌ Client error: {e}")
            finally:
                writer.close()
                await writer.wait_closed()
        
        try:
            server = await asyncio.start_server(
                handle_client,
                self.config.get("gateway", {}).get("host", "127.0.0.1"),
                self.gateway_port
            )
            
            async with server:
                logger.info(f"✅ Gateway running on port {self.gateway_port}")
                await server.serve_forever()
        except Exception as e:
            logger.error(f"❌ Failed to start gateway: {e}")

async def main():
    bridge = OpenClawBridge()
    await bridge.start_gateway_server()

if __name__ == "__main__":
    asyncio.run(main())
