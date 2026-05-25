#!/usr/bin/env python3
"""
Neo-Assistant Test Client
Tests communication with the running neo_ai_daemon via Unix socket
"""

import socket
import json
import time
import os
import sys

def send_command(command_text, domain="general"):
    """Send command to neo daemon via Unix socket"""
    
    socket_path = os.path.expanduser("~/.neo/neo_ai.sock")
    
    if not os.path.exists(socket_path):
        print(f"❌ Socket not found at {socket_path}")
        print("   Make sure neo_ai_daemon.py is running")
        return None
    
    try:
        # Connect to daemon
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.connect(socket_path)
        print(f"✅ Connected to daemon socket")
        
        # Prepare command
        msg = {
            "id": f"test_{int(time.time())}",
            "command": command_text,
            "domain": domain,
            "mode": "quick"
        }
        
        # Send JSON command
        client.sendall(json.dumps(msg).encode() + b'\n')
        print(f"📤 Sent: {command_text}")
        
        # Receive response
        response = client.recv(4096).decode()
        client.close()
        
        if response:
            print(f"📥 Response: {response}")
            try:
                data = json.loads(response)
                return data
            except:
                return response
        else:
            print("❌ No response from daemon")
            return None
            
    except FileNotFoundError:
        print(f"❌ Socket file not found: {socket_path}")
        return None
    except ConnectionRefusedError:
        print(f"❌ Connection refused - daemon might not be running")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_mcp_system():
    """Test MCP protocol system"""
    print("\n" + "="*60)
    print("Testing MCP Protocol System")
    print("="*60)
    
    try:
        from mcp_bridge import get_mcp_bridge
        print("✅ MCP Bridge imported")
        
        bridge = get_mcp_bridge(auto_approve=True)
        print("✅ MCP Bridge initialized")
        
        # Test system analysis
        print("\n📊 Testing System Analysis...")
        result = bridge.analyze_system('quick')
        print(f"   Result: {str(result)[:100]}...")
        
        # Test available protocols
        print("\n📋 Available MCP Protocols:")
        protocols = bridge.get_available_protocols()
        for p in protocols:
            print(f"   - {p}")
        
    except Exception as e:
        print(f"❌ MCP system error: {e}")


def main():
    print("""
╔════════════════════════════════════════════════════╗
║     NEO-ASSISTANT DAEMON TEST CLIENT              ║
╚════════════════════════════════════════════════════╝
    """)
    
    print("Waiting for daemon to initialize (checking socket)...")
    time.sleep(2)
    
    # Check if socket exists
    socket_path = os.path.expanduser("~/.neo/neo_ai.sock")
    if not os.path.exists(socket_path):
        print(f"⏳ Socket not ready yet: {socket_path}")
        print("   Daemon is still initializing...")
        print("   Trying again in 5 seconds...\n")
        time.sleep(5)
    
    if os.path.exists(socket_path):
        print(f"✅ Socket ready: {socket_path}\n")
        
        # Test basic commands
        print("="*60)
        print("Test 1: Basic Status Check")
        print("="*60)
        result = send_command("What is your status?")
        
        print("\n" + "="*60)
        print("Test 2: System Information")
        print("="*60)
        result = send_command("Tell me about the system")
        
        print("\n" + "="*60)
        print("Test 3: Simple Query")
        print("="*60)
        result = send_command("Hello, how are you?")
        
    else:
        print(f"❌ Socket still not ready after wait")
        print("   The daemon may still be initializing...")
        print("   Please wait a bit longer and run this script again\n")
    
    # Test MCP system
    test_mcp_system()
    
    print("\n" + "="*60)
    print("✅ Test complete")
    print("="*60)


if __name__ == "__main__":
    main()
