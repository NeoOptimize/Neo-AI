#!/usr/bin/env python3
"""
Neo AI Daemon v1.1.0 - Enhanced with MCP Protocol Support
Combines Unix socket IPC from local project with MCP protocol from official Neo-AI

Features:
- Unix domain socket communication (JSON protocol)
- MCP (Model Context Protocol) support
- Multi-backend AI support (Ollama, LM Studio, DigitalOcean)
- Tool execution with 31+ operations
- Voice command processing
- Memory persistence with ChromaDB
"""

import socket
import json
import logging
import os
import sys
import signal
from pathlib import Path
from typing import Dict, Any, Optional
import threading
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('NeoAIDaemon')

class NeoAIDaemonV11:
    """Enhanced Neo AI Daemon with MCP support."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize daemon with unified configuration."""
        self.config = config or {}
        self.socket_path = Path.home() / '.neo' / 'neo_ai.sock'
        self.socket_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Remove existing socket if present
        if self.socket_path.exists():
            self.socket_path.unlink()
        
        self.server_socket = None
        self.running = False
        self.client_threads = []
        
        # Load MCP protocol support if available
        self.mcp_enabled = False
        try:
            from src.mcp_protocol import mcp
            self.mcp = mcp
            self.mcp_enabled = True
            logger.info("MCP Protocol support enabled")
        except ImportError:
            logger.warning("MCP Protocol not available, using standard tool dispatcher")
            self.mcp = None
        
        # Load tools
        try:
            from tools_v2 import NEOToolsV2
            self.tools = NEOToolsV2
            logger.info("Loaded 31 computer operations from tools_v2")
        except ImportError as e:
            logger.error(f"Failed to load tools: {e}")
            self.tools = None
        
        # Load AI core
        try:
            from src.ai_core import NeoAI
            self.ai = NeoAI(self.config)
            logger.info(f"AI Core initialized with {self.config.get('mode', 'lm_studio')} backend")
        except ImportError as e:
            logger.warning(f"AI Core not available: {e}")
            self.ai = None
        
        # Load memory system
        try:
            from memory import NEOMemory
            self.memory = NEOMemory()
            logger.info("Memory system initialized")
        except ImportError as e:
            logger.warning(f"Memory system not available: {e}")
            self.memory = None
    
    def handle_client(self, client_socket: socket.socket, client_address: str):
        """Handle incoming client connection."""
        logger.info(f"New client connected: {client_address}")
        
        try:
            while self.running:
                # Receive data
                data = b''
                try:
                    client_socket.settimeout(30)
                    while True:
                        chunk = client_socket.recv(4096)
                        if not chunk:
                            break
                        data += chunk
                        # Check if we have a complete JSON message
                        if len(data) > 0 and data.endswith(b'\n'):
                            break
                except socket.timeout:
                    continue
                
                if not data:
                    break
                
                try:
                    # Parse JSON command
                    message = json.loads(data.decode())
                    logger.debug(f"Received command: {message.get('action')}")
                    
                    # Process command
                    response = self.process_command(message)
                    
                    # Send response
                    response_json = json.dumps(response) + '\n'
                    client_socket.sendall(response_json.encode())
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON received: {e}")
                    error_response = {
                        'success': False,
                        'error': 'Invalid JSON format',
                        'details': str(e)
                    }
                    client_socket.sendall((json.dumps(error_response) + '\n').encode())
                except Exception as e:
                    logger.error(f"Error processing command: {e}")
                    error_response = {
                        'success': False,
                        'error': str(e),
                        'details': str(type(e).__name__)
                    }
                    client_socket.sendall((json.dumps(error_response) + '\n').encode())
        
        except Exception as e:
            logger.error(f"Client connection error: {e}")
        finally:
            client_socket.close()
            logger.info(f"Client disconnected: {client_address}")
    
    def process_command(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming command with MCP or tool dispatch."""
        action = message.get('action')
        payload = message.get('payload', {})
        
        logger.debug(f"Processing action: {action}")
        
        # Try MCP protocol first if enabled
        if self.mcp_enabled and self.mcp:
            try:
                result = self.mcp.handle_request(action, payload)
                return {
                    'success': True,
                    'result': result,
                    'protocol': 'mcp'
                }
            except Exception as e:
                logger.debug(f"MCP handler failed for {action}: {e}")
        
        # Fall back to tool dispatch
        if self.tools:
            try:
                if hasattr(self.tools, 'DISPATCH') and action in self.tools.DISPATCH:
                    result = self.tools.DISPATCH[action](payload)
                    if hasattr(result, 'to_dict'):
                        result = result.to_dict()
                    return {
                        'success': True,
                        'result': result,
                        'protocol': 'tool_dispatch'
                    }
            except Exception as e:
                logger.error(f"Tool dispatch failed: {e}")
        
        # Try AI core for natural language
        if self.ai:
            try:
                if action == 'chat' or action == 'ask':
                    prompt = payload.get('prompt') or payload.get('text')
                    response = self.ai.process_request(prompt)
                    return {
                        'success': True,
                        'result': response,
                        'protocol': 'ai_core'
                    }
            except Exception as e:
                logger.error(f"AI core error: {e}")
        
        # Store in memory if available
        if self.memory:
            try:
                self.memory.add_experience(action, payload)
            except Exception as e:
                logger.debug(f"Memory storage error: {e}")
        
        return {
            'success': False,
            'error': f'Unknown action: {action}',
            'available_protocols': ['mcp' if self.mcp_enabled else None, 'tool_dispatch', 'ai_core']
        }
    
    def start(self):
        """Start the daemon server."""
        try:
            self.server_socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.server_socket.bind(str(self.socket_path))
            self.server_socket.listen(5)
            
            # Set permissions
            os.chmod(self.socket_path, 0o600)
            
            self.running = True
            logger.info(f"Neo AI Daemon v1.1.0 started at {self.socket_path}")
            logger.info(f"Backends: MCP={self.mcp_enabled}, Tools=True, AI={self.ai is not None}")
            
            # Accept connections
            while self.running:
                try:
                    client_socket, _ = self.server_socket.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, 'local'),
                        daemon=True
                    )
                    client_thread.start()
                    self.client_threads.append(client_thread)
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    if self.running:
                        logger.error(f"Accept error: {e}")
        
        except Exception as e:
            logger.error(f"Daemon startup failed: {e}")
            raise
        finally:
            self.stop()
    
    def stop(self):
        """Stop the daemon server."""
        logger.info("Stopping daemon...")
        self.running = False
        
        if self.server_socket:
            self.server_socket.close()
        
        if self.socket_path.exists():
            self.socket_path.unlink()
        
        logger.info("Daemon stopped")

def start_daemon(config: Dict[str, Any] = None):
    """Start the Neo AI Daemon."""
    daemon = NeoAIDaemonV11(config)
    
    # Set up signal handlers
    def signal_handler(signum, frame):
        logger.info("Received signal, shutting down...")
        daemon.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start daemon
    try:
        daemon.start()
    except KeyboardInterrupt:
        logger.info("Daemon interrupted by user")
        daemon.stop()
    except Exception as e:
        logger.error(f"Daemon error: {e}")
        daemon.stop()
        sys.exit(1)

if __name__ == '__main__':
    import yaml
    
    # Load config
    config_path = Path(__file__).parent / 'config' / 'config.yaml'
    if config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}
    
    logger.info("Neo AI Daemon v1.1.0 - Starting...")
    start_daemon(config)
