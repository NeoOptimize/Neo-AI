#!/usr/bin/env python3
"""
NEO AI Daemon - Background Voice Command Service
Runs as a systemd service and provides voice command interface
"""
import os
import sys
import socket
import json
import logging
from pathlib import Path
from datetime import datetime
import threading
import time
import queue

# Setup logging
log_dir = Path.home() / ".neo" / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / "neo_ai_daemon.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("NEO-AI")

# Add NEO module path
sys.path.insert(0, os.path.expanduser("~/neo-ai"))

try:
    from memory import NEOMemory
    from brain_v2 import CGCAgent
except ImportError as e:
    logger.error(f"Failed to import NEO modules: {e}")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────
# DAEMON CONFIGURATION
# ─────────────────────────────────────────────────────────────────

DAEMON_PORT = 9999
DAEMON_SOCKET = Path.home() / ".neo" / "neo_ai.sock"
CONFIG_FILE = Path.home() / ".neo" / "neo_ai_daemon.json"

# ─────────────────────────────────────────────────────────────────
# DAEMON CLASS
# ─────────────────────────────────────────────────────────────────

class NEOAIDaemon:
    """Background NEO AI service"""
    
    def __init__(self):
        logger.info("Initializing NEO AI Daemon")
        self.memory = NEOMemory()
        self.agent = CGCAgent(self.memory)
        self.running = True
        self.command_queue = queue.Queue()
        self.response_dict = {}
        
        self._load_config()
        self._init_socket()
    
    def _load_config(self):
        """Load daemon configuration"""
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE) as f:
                    self.config = json.load(f)
            else:
                self.config = {
                    "auto_response": True,
                    "log_level": "INFO",
                    "enable_voice": True,
                    "enable_tts": True,
                    "response_timeout": 30,
                }
                self._save_config()
        except Exception as e:
            logger.error(f"Config load error: {e}")
            self.config = {}
    
    def _save_config(self):
        """Save daemon configuration"""
        try:
            CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Config save error: {e}")
    
    def _init_socket(self):
        """Initialize Unix socket for IPC"""
        try:
            if DAEMON_SOCKET.exists():
                DAEMON_SOCKET.unlink()
            
            self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind(str(DAEMON_SOCKET))
            self.socket.listen(5)
            self.socket.setblocking(False)
            
            logger.info(f"Socket initialized: {DAEMON_SOCKET}")
        except Exception as e:
            logger.error(f"Socket init error: {e}")
    
    def run(self):
        """Main daemon loop"""
        logger.info("NEO AI Daemon started")
        
        # Start worker threads
        threading.Thread(target=self._socket_listener, daemon=True).start()
        threading.Thread(target=self._command_processor, daemon=True).start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
            self.shutdown()
    
    def _socket_listener(self):
        """Listen for incoming commands via socket"""
        logger.info("Socket listener started")
        
        while self.running:
            try:
                # Accept connection with timeout
                self.socket.settimeout(1.0)
                try:
                    conn, _ = self.socket.accept()
                except socket.timeout:
                    continue
                
                # Handle connection in thread
                threading.Thread(
                    target=self._handle_connection,
                    args=(conn,),
                    daemon=True
                ).start()
            
            except Exception as e:
                if self.running:
                    logger.error(f"Socket error: {e}")
                time.sleep(1)
    
    def _handle_connection(self, conn: socket.socket):
        """Handle incoming socket connection"""
        try:
            # Receive command
            data = conn.recv(4096).decode('utf-8')
            if not data:
                conn.close()
                return
            
            try:
                cmd = json.loads(data)
                
                # Fast path for status requests
                if cmd.get('action') == 'status':
                    self._send_response(conn, {
                        'success': True,
                        'daemon_pid': os.getpid(),
                        'timestamp': datetime.now().isoformat()
                    })
                    conn.close()
                    return
                
                cmd_id = cmd.get('id', str(int(time.time())))
                logger.info(f"[{cmd_id}] Received: {cmd.get('action', 'unknown')}")
                
                # Queue for processing
                self.command_queue.put({
                    'id': cmd_id,
                    'cmd': cmd,
                    'timestamp': datetime.now().isoformat(),
                    'conn': conn
                })
            
            except json.JSONDecodeError:
                logger.error("Invalid JSON received")
                self._send_response(conn, {'error': 'Invalid JSON', 'success': False})
                conn.close()
        
        except Exception as e:
            logger.error(f"Connection error: {e}")
            try:
                conn.close()
            except:
                pass
    
    def _command_processor(self):
        """Process queued commands"""
        logger.info("Command processor started")
        
        while self.running:
            try:
                # Get command with timeout
                try:
                    item = self.command_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                cmd_id = item['id']
                cmd = item['cmd']
                conn = item['conn']
                action = cmd.get('action', 'unknown')
                
                try:
                    logger.info(f"[{cmd_id}] Processing action: {action}")
                    
                    if action == 'chat':
                        response = self.agent.chat(cmd.get('message', ''))
                    elif action == 'tool':
                        tool_name = cmd.get('tool')
                        args = cmd.get('args', [])
                        response = self.agent.chat(f"Execute tool {tool_name} with arguments {args}")
                    elif action == 'system':
                        sys_action = cmd.get('sys_action', '')
                        response = self.agent.chat(f"System action requested: {sys_action}")
                    else:
                        response = self.agent.chat(str(cmd))
                    
                    # Send response
                    self._send_response(conn, {
                        'success': True,
                        'id': cmd_id,
                        'status': 'success',
                        'response': response,
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    logger.info(f"[{cmd_id}] Response sent")
                
                except Exception as e:
                    logger.error(f"[{cmd_id}] Processing error: {e}")
                    self._send_response(conn, {
                        'success': False,
                        'id': cmd_id,
                        'status': 'error',
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    })
                finally:
                    try:
                        conn.close()
                    except:
                        pass
            
            except Exception as e:
                logger.error(f"Processor error: {e}")
                time.sleep(1)
    
    def _send_response(self, conn: socket.socket, data: dict):
        """Send response via socket"""
        try:
            response = json.dumps(data).encode('utf-8')
            conn.sendall(response)
        except Exception as e:
            logger.error(f"Response send error: {e}")
    
    def shutdown(self):
        """Shutdown daemon"""
        logger.info("Shutting down NEO AI Daemon")
        self.running = False
        
        try:
            self.socket.close()
        except:
            pass
        
        if DAEMON_SOCKET.exists():
            DAEMON_SOCKET.unlink()
        
        logger.info("NEO AI Daemon stopped")
        sys.exit(0)


def main():
    """Main entry point"""
    daemon = NEOAIDaemon()
    daemon.run()


if __name__ == "__main__":
    main()
