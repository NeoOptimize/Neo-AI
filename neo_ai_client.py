#!/usr/bin/env python3
"""
NEO AI Client - Send commands to NEO AI daemon
Communicates via Unix socket for IPC
"""
import socket
import json
import sys
import time
from pathlib import Path
from datetime import datetime

DAEMON_SOCKET = Path.home() / ".neo" / "neo_ai.sock"

def send_command(command: str, timeout: int = 30):
    """Send command to NEO AI daemon"""
    
    if not DAEMON_SOCKET.exists():
        print(f"❌ Daemon socket not found: {DAEMON_SOCKET}")
        print("   Start daemon with: systemctl --user start neo-ai")
        return
    
    try:
        # Connect to daemon
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(str(DAEMON_SOCKET))
        
        # Send command
        cmd_obj = {
            'id': str(int(time.time() * 1000)),
            'command': command,
            'timestamp': datetime.now().isoformat()
        }
        
        sock.sendall(json.dumps(cmd_obj).encode('utf-8'))
        
        print(f"📤 Command sent: {command}")
        print(f"⏳ Waiting for response...")
        
        # Receive response
        response = sock.recv(8192).decode('utf-8')
        result = json.loads(response)
        
        if result.get('status') == 'success':
            print(f"✅ Response:")
            print(f"{result.get('response', 'No response')}")
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        sock.close()
    
    except socket.timeout:
        print(f"❌ Timeout waiting for response ({timeout}s)")
    except ConnectionRefusedError:
        print(f"❌ Could not connect to daemon")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    if len(sys.argv) < 2:
        print("Usage: neo_ai_client.py 'command'")
        print("\nExamples:")
        print("  neo_ai_client.py 'what is python?'")
        print("  neo_ai_client.py 'write a hello world script'")
        sys.exit(1)
    
    command = ' '.join(sys.argv[1:])
    send_command(command)


if __name__ == "__main__":
    main()
