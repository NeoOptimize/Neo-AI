import os
import sys
import json
from pathlib import Path
from typing import Dict, List
import socket

class NEOCLIServer:
    """
    NEO AI CLI Server - Unified interface for desktop, VS Code, and terminal
    Communicates with daemon via Unix socket
    """
    
    def __init__(self):
        self.socket_path = Path.home() / ".neo" / "neo_ai.sock"
        self.commands = {
            "chat": self.handle_chat,
            "voice": self.handle_voice,
            "tool": self.handle_tool,
            "system": self.handle_system,
            "config": self.handle_config,
            "status": self.handle_status,
        }
    
    def send_command(self, cmd: Dict) -> Dict:
        """Send command to daemon via socket"""
        try:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.connect(str(self.socket_path))
            sock.sendall(json.dumps(cmd).encode() + b'\n')
            
            response = b''
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                response += data
            
            sock.close()
            return json.loads(response.decode())
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def handle_chat(self, args: List[str]) -> None:
        """Text chat with AI"""
        if not args:
            print("Usage: neo chat \"your message\"")
            return
        
        message = " ".join(args)
        cmd = {
            "action": "chat",
            "message": message,
            "source": "cli"
        }
        
        result = self.send_command(cmd)
        
        if result.get("success"):
            print(f"\n🤖 NEO AI: {result.get('response', 'Processing...')}\n")
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    def handle_voice(self, args: List[str]) -> None:
        """Trigger voice command"""
        cmd = {
            "action": "voice",
            "timeout": int(args[0]) if args else 15,
            "source": "cli"
        }
        
        print("🎤 Listening for voice command...")
        result = self.send_command(cmd)
        
        if result.get("success"):
            print(f"✅ Recognized: {result.get('transcribed_text', '')}")
            print(f"📝 Response: {result.get('response', '')}")
        else:
            print(f"❌ Voice error: {result.get('error', 'No speech detected')}")
    
    def handle_tool(self, args: List[str]) -> None:
        """Execute computer control tool"""
        if len(args) < 2:
            print("Usage: neo tool <tool_name> [args...]")
            print("Tools: shell, read_file, write_file, browser_control, list_dir, etc.")
            return
        
        tool_name = args[0]
        tool_args = args[1:]
        
        # Parse tool arguments
        cmd = {
            "action": "tool",
            "tool": tool_name,
            "args": tool_args,
            "source": "cli"
        }
        
        result = self.send_command(cmd)
        
        if result.get("success"):
            print(f"✅ Result: {result.get('output', 'Done')}")
        else:
            print(f"❌ Error: {result.get('error', 'Tool failed')}")
    
    def handle_system(self, args: List[str]) -> None:
        """System control: volume, brightness, screenshot"""
        if not args:
            print("Usage: neo system <action>")
            print("Actions: vol_up, vol_down, vol_mute, bright_up, bright_down, screenshot")
            return
        
        action = args[0]
        cmd = {
            "action": "system",
            "system_action": action,
            "source": "cli"
        }
        
        result = self.send_command(cmd)
        
        if result.get("success"):
            print(f"✅ {action.upper()}: {result.get('output', 'Done')}")
        else:
            print(f"❌ Error: {result.get('error', 'Failed')}")
    
    def handle_config(self, args: List[str]) -> None:
        """Manage configuration"""
        if not args:
            print("Usage: neo config <command>")
            print("Commands: show, set, reset")
            return
        
        subcommand = args[0]
        
        if subcommand == "show":
            config_file = Path.home() / ".neo" / "neo_ai_daemon.json"
            if config_file.exists():
                print(config_file.read_text())
            else:
                print("❌ Config file not found")
        
        elif subcommand == "set" and len(args) >= 3:
            key = args[1]
            value = args[2]
            cmd = {
                "action": "config",
                "config_action": "set",
                "key": key,
                "value": value,
                "source": "cli"
            }
            result = self.send_command(cmd)
            print(f"✅ Updated {key}" if result.get("success") else f"❌ Error: {result.get('error')}")
        
        elif subcommand == "reset":
            cmd = {
                "action": "config",
                "config_action": "reset",
                "source": "cli"
            }
            result = self.send_command(cmd)
            print("✅ Config reset" if result.get("success") else f"❌ Error: {result.get('error')}")
    
    def handle_status(self, args: List[str]) -> None:
        """Check NEO AI status"""
        cmd = {"action": "status", "source": "cli"}
        result = self.send_command(cmd)
        
        if result.get("success"):
            print("\n╔════════════════════════════════════╗")
            print("║          NEO AI Status             ║")
            print("╠════════════════════════════════════╣")
            print(f"║ Status: ✅ Online                  ║")
            print(f"║ Daemon: {result.get('daemon_pid', 'N/A'):<22} ║")
            print(f"║ Models: {result.get('model_count', 0):<22} ║")
            print(f"║ Voice: {'✅ Ready' if result.get('audio_ready') else '❌ Failed':<22} ║")
            print("╚════════════════════════════════════╝\n")
        else:
            print("❌ NEO AI Daemon offline")
    
    def run(self, argv: List[str]) -> None:
        """Main CLI entry point"""
        if len(argv) < 2:
            self.print_help()
            return
        
        command = argv[1]
        args = argv[2:] if len(argv) > 2 else []
        
        if command in self.commands:
            self.commands[command](args)
        else:
            print(f"❌ Unknown command: {command}")
            self.print_help()
    
    def print_help(self) -> None:
        """Print help message"""
        help_text = """
╔═══════════════════════════════════════════════════════════════╗
║              N.E.O AI - CLI Interface                         ║
╚═══════════════════════════════════════════════════════════════╝

USAGE: neo <command> [args]

COMMANDS:
  chat <message>              Text chat with AI
  voice [timeout]             Trigger voice command (default 15s)
  tool <name> [args]          Execute computer control tool
  system <action>             Control system (vol, brightness, screenshot)
  config <cmd>                Manage configuration
  status                      Check daemon status

EXAMPLES:
  neo chat "What's the weather?"
  neo voice
  neo tool shell "ls -la"
  neo tool browser_control open https://google.com
  neo system vol_up
  neo system screenshot
  neo config show
  neo status

TOOLS AVAILABLE:
  - shell: Execute terminal commands
  - read_file: Read file contents
  - write_file: Create/edit files
  - browser_control: Open URLs, search web
  - list_dir: List directory contents
  - get_system_info: CPU, memory, disk usage
  - list_processes: Show running processes
  - system_control: Volume, brightness, screenshots

For more help: neo --help
        """
        print(help_text)

def main():
    server = NEOCLIServer()
    server.run(sys.argv)

if __name__ == "__main__":
    main()
