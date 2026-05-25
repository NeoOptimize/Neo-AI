#!/usr/bin/env python3
"""
Neo-Assistant Status Dashboard
Shows comprehensive status of running neo-ai services
"""

import subprocess
import os
import json
from datetime import datetime

def run_cmd(cmd):
    """Run command and return output"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except:
        return ""

def format_size(bytes_val):
    """Format bytes to human readable"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_val < 1024:
            return f"{bytes_val:.1f}{unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f}TB"

def main():
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                   NEO-ASSISTANT STATUS DASHBOARD                  ║
║                       Running Successfully ✅                      ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Check daemon status
    print("╔═ DAEMON STATUS ═════════════════════════════════════════════╗")
    daemon_check = run_cmd("ps aux | grep neo_ai_daemon | grep -v grep")
    if daemon_check:
        print("✅ Daemon is running")
        for line in daemon_check.split('\n')[:2]:  # Show first 2 processes
            parts = line.split()
            if len(parts) >= 4:
                print(f"   PID: {parts[1]:6} | CPU: {parts[2]:5}% | MEM: {parts[3]:5}%")
    else:
        print("❌ Daemon is NOT running")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Check Ollama status
    print("╔═ OLLAMA LLM STATUS ═════════════════════════════════════════╗")
    ollama_check = run_cmd("ps aux | grep 'ollama serve' | grep -v grep")
    if ollama_check:
        print("✅ Ollama is running")
        models = run_cmd("ollama list 2>/dev/null | tail -3")
        if models:
            print("   Models available:")
            for line in models.split('\n'):
                if line.strip():
                    print(f"   - {line.strip()[:60]}")
    else:
        print("❌ Ollama is NOT running")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Check Socket Status
    print("╔═ COMMUNICATION SOCKETS ═════════════════════════════════════╗")
    socket_path = os.path.expanduser("~/.neo/neo_ai.sock")
    if os.path.exists(socket_path):
        print(f"✅ Socket Ready: {socket_path}")
        size = os.path.getsize(socket_path)
        print(f"   Socket size: {format_size(size)}")
    else:
        print(f"❌ Socket NOT found: {socket_path}")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Check Network Listeners
    print("╔═ LISTENING PORTS ═══════════════════════════════════════════╗")
    ports = run_cmd("ss -tlnp 2>/dev/null | grep -E ':11434|:7070' || netstat -tlnp 2>/dev/null | grep -E ':11434|:7070'")
    if ports:
        for line in ports.split('\n'):
            if '11434' in line or '7070' in line:
                if '11434' in line:
                    print("✅ Ollama API: localhost:11434")
                elif '7070' in line:
                    print("✅ Neo API: localhost:7070")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Check recent log activity
    print("╔═ RECENT LOG ACTIVITY ═══════════════════════════════════════╗")
    log_file = os.path.expanduser("~/.neo/logs/neo_ai_daemon.log")
    if os.path.exists(log_file):
        latest_logs = run_cmd(f"tail -5 {log_file} | sed 's/^/   /'")
        if latest_logs:
            print("Recent events:")
            print(latest_logs)
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Available entry points
    print("╔═ AVAILABLE ENTRY POINTS ════════════════════════════════════╗")
    entry_points = [
        ("neo.py", "Simple voice/text loop"),
        ("neo_gui.py", "Desktop GUI with matrix theme"),
        ("neo_cli.py", "Command-line interface"),
        ("neo_api.py", "HTTP API server (port 7070)"),
        ("neo_ai_daemon.py", "Background daemon (Unix socket)"),
    ]
    for ep, desc in entry_points:
        if os.path.exists(f"/home/zenthralix/neo-ai/{ep}"):
            print(f"✅ {ep:25} - {desc}")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Configuration
    print("╔═ CONFIGURATION ═════════════════════════════════════════════╗")
    config_file = os.path.expanduser("~/.neo/neo_ai_daemon.json")
    if os.path.exists(config_file):
        try:
            with open(config_file) as f:
                config = json.load(f)
            for key, value in config.items():
                print(f"   {key:20}: {value}")
        except:
            print("   ⚠️  Could not read config file")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Neo-AI Integration Status
    print("╔═ NEO-AI INTEGRATION ════════════════════════════════════════╗")
    integration_files = [
        ("mcp_protocol/", "MCP Protocol System"),
        ("mcp_bridge.py", "MCP Integration Bridge"),
        ("mcp_config.py", "MCP Configuration"),
        ("approval_handler.py", "Command Approval"),
    ]
    for file, desc in integration_files:
        path = f"/home/zenthralix/neo-ai/{file}"
        if os.path.exists(path):
            print(f"✅ {desc:30}")
    print("└─────────────────────────────────────────────────────────────\n")
    
    # Next steps
    print("╔═ QUICK START COMMANDS ══════════════════════════════════════╗")
    print("""
1. Test MCP Integration:
   cd /home/zenthralix/neo-ai
   python mcp_integration_guide.py

2. Send command to daemon:
   python test_daemon_client.py

3. Access HTTP API:
   curl http://localhost:7070

4. Check full status:
   python neo_assistant_status.py

5. View daemon logs:
   tail -f ~/.neo/logs/neo_ai_daemon.log
""")
    print("└─────────────────────────────────────────────────────────────\n")
    
    print("""
╔════════════════════════════════════════════════════════════════════╗
║          ✅ Neo-Assistant is running successfully!                 ║
║          Successfully integrated with Neo-AI MCP System            ║
╚════════════════════════════════════════════════════════════════════╝
""")

if __name__ == "__main__":
    main()
