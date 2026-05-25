#!/usr/bin/env python3
"""
NEO - Neural Execution Operator
Neo-like AI Assistant with Interactive Web Interface
Provides: Voice commands, chat, system control, and computer automation
"""

import asyncio
import json
import os
import sys
import socket
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import threading
import subprocess

# Try to import optional dependencies
try:
    from http.server import HTTPServer, SimpleHTTPRequestHandler
    import socketserver
except ImportError:
    HTTPServer = None


class NeoUI:
    """Interactive Neo-like UI for NEO AI Assistant"""
    
    def __init__(self, socket_path: str = None, web_port: int = 8765):
        self.socket_path = socket_path or os.path.expanduser("~/.neo/neo_ai.sock")
        self.web_port = web_port
        self.is_running = False
        self.messages = []
        self.start_time = datetime.now()
        
        # Ensure socket directory exists
        socket_dir = os.path.dirname(self.socket_path)
        os.makedirs(socket_dir, exist_ok=True)
    
    def format_message(self, role: str, content: str, timestamp: str = None) -> Dict:
        """Format a message for display"""
        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S")
        
        return {
            "role": role,
            "content": content,
            "timestamp": timestamp
        }
    
    def send_to_daemon(self, action: str, **kwargs) -> Optional[Dict]:
        """Send command to NEO daemon via Unix socket"""
        try:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.connect(self.socket_path)
            
            message = {
                "action": action,
                "source": "neo-ui",
                **kwargs
            }
            
            sock.sendall(json.dumps(message).encode() + b'\n')
            
            # Receive response
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
                try:
                    return json.loads(response.decode())
                except json.JSONDecodeError:
                    continue
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Connection error: {str(e)}"
            }
        finally:
            try:
                sock.close()
            except:
                pass
    
    def display_header(self):
        """Display Neo-like header"""
        print("\033[1;36m")  # Cyan bold
        print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║          ⬡ NEO - Neural Execution Operator                       ║
║              Neo-like AI Assistant v2.0                       ║
║                                                                  ║
║   Voice Enabled | Local LLM | Computer Control | Interactive UI ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
        """)
        print("\033[0m")  # Reset
    
    def display_status(self):
        """Display system status"""
        uptime = datetime.now() - self.start_time
        print("\n" + "="*66)
        print(f"\033[1;32m✓ NEO System Status:\033[0m")
        print(f"  • Socket: {self.socket_path}")
        print(f"  • Web Interface: http://localhost:{self.web_port}")
        print(f"  • Status: \033[1;32mOnline\033[0m")
        print(f"  • Uptime: {str(uptime).split('.')[0]}")
        print(f"  • Model: qwen2.5-coder:1.5b-instruct-q4_K_M")
        print(f"  • Backend: Ollama (localhost:11434)")
        print("="*66 + "\n")
    
    def display_menu(self):
        """Display interactive menu"""
        print("\033[1;36mNEO Command Menu:\033[0m")
        print("  1. Voice Command        (speak to NEO)")
        print("  2. Chat Mode            (text conversation)")
        print("  3. System Control       (OS automation)")
        print("  4. Screenshot           (capture screen)")
        print("  5. Model Status         (check LLM status)")
        print("  6. Open Web UI          (browser interface)")
        print("  7. Exit                 (shutdown NEO)")
        print()
    
    def voice_command(self):
        """Execute voice command"""
        print("\n\033[1;33m🎤 Voice Command Mode\033[0m")
        print("Sending voice request to daemon...")
        
        response = self.send_to_daemon(
            "voice",
            timeout=15,
            source="neo-ui"
        )
        
        if response and response.get("success"):
            text = response.get("transcribed_text", "")
            if text:
                print(f"\n\033[1;32m✓ Understood:\033[0m {text}")
                self.messages.append(self.format_message("user", text))
                
                # Send to chat
                chat_response = self.send_to_daemon(
                    "chat",
                    message=text,
                    source="neo-ui"
                )
                
                if chat_response and chat_response.get("success"):
                    reply = chat_response.get("response", "")
                    print(f"\n\033[1;36mNEO:\033[0m {reply}\n")
                    self.messages.append(self.format_message("assistant", reply))
        else:
            print(f"\033[1;31m✗ Error:\033[0m {response.get('error', 'Unknown error')}\n")
    
    def chat_mode(self):
        """Interactive chat mode"""
        print("\n\033[1;33m💬 Chat Mode\033[0m")
        print("Type 'exit' to return to menu\n")
        
        while True:
            try:
                user_input = input("\033[1;32mYou:\033[0m ").strip()
                
                if user_input.lower() == 'exit':
                    break
                
                if not user_input:
                    continue
                
                self.messages.append(self.format_message("user", user_input))
                
                print("\033[1;36mNEO:\033[0m Thinking...", end="", flush=True)
                
                response = self.send_to_daemon(
                    "chat",
                    message=user_input,
                    source="neo-ui"
                )
                
                print("\r" + " "*50 + "\r", end="")  # Clear "Thinking..." line
                
                if response and response.get("success"):
                    reply = response.get("response", "")
                    print(f"\033[1;36mNEO:\033[0m {reply}\n")
                    self.messages.append(self.format_message("assistant", reply))
                else:
                    error = response.get("error", "Unknown error") if response else "No response"
                    print(f"\033[1;31m✗ Error:\033[0m {error}\n")
            
            except KeyboardInterrupt:
                print("\n")
                break
            except Exception as e:
                print(f"\033[1;31m✗ Error:\033[0m {str(e)}\n")
    
    def system_control(self):
        """System control menu"""
        print("\n\033[1;33m⚙️  System Control\033[0m")
        print("  1. Take Screenshot")
        print("  2. List Processes")
        print("  3. System Info")
        print("  4. Back to Menu")
        print()
        
        choice = input("Select option: ").strip()
        
        if choice == "1":
            response = self.send_to_daemon("screenshot", source="neo-ui")
            if response and response.get("success"):
                print(f"✓ Screenshot saved: {response.get('output')}\n")
            else:
                print(f"✗ Error: {response.get('error')}\n")
        
        elif choice == "2":
            try:
                result = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=5)
                processes = result.stdout.split('\n')[:10]
                print("\n" + "\n".join(processes) + "\n")
            except Exception as e:
                print(f"✗ Error: {str(e)}\n")
        
        elif choice == "3":
            try:
                result = subprocess.run(["uname", "-a"], capture_output=True, text=True)
                print(f"\n{result.stdout}\n")
            except Exception as e:
                print(f"✗ Error: {str(e)}\n")
    
    def check_model_status(self):
        """Check Ollama model status"""
        print("\n\033[1;33m🤖 Model Status\033[0m")
        print("Checking Ollama models...")
        
        try:
            result = subprocess.run(
                ["curl", "-s", "http://localhost:11434/api/tags"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                models = data.get("models", [])
                
                if models:
                    print(f"\n\033[1;32m✓ Available Models ({len(models)}):\033[0m")
                    for model in models[:5]:
                        name = model.get("name", "unknown")
                        print(f"  • {name}")
                    if len(models) > 5:
                        print(f"  ... and {len(models) - 5} more")
                else:
                    print("\n\033[1;31m✗ No models found. Run: ollama pull qwen2.5-coder\033[0m")
            else:
                print("\n\033[1;31m✗ Cannot connect to Ollama\033[0m")
                print("  Make sure Ollama is running: ollama serve")
        
        except Exception as e:
            print(f"\n\033[1;31m✗ Error:\033[0m {str(e)}")
        
        print()
    
    def open_web_ui(self):
        """Open web-based UI"""
        print("\n\033[1;33m🌐 Opening Web Interface\033[0m")
        url = f"http://localhost:{self.web_port}"
        print(f"Opening {url}...\n")
        
        # Try to open in default browser
        try:
            import webbrowser
            webbrowser.open(url)
            print(f"✓ Web UI should open in your browser")
            print(f"  If not, manually visit: {url}\n")
        except:
            print(f"  Visit {url} in your web browser\n")
    
    def run(self):
        """Main interactive loop"""
        self.is_running = True
        
        try:
            self.display_header()
            self.display_status()
            
            while self.is_running:
                self.display_menu()
                
                try:
                    choice = input("\033[1;36mSelect option (1-7):\033[0m ").strip()
                    
                    if choice == "1":
                        self.voice_command()
                    elif choice == "2":
                        self.chat_mode()
                    elif choice == "3":
                        self.system_control()
                    elif choice == "4":
                        response = self.send_to_daemon("screenshot", source="neo-ui")
                        if response and response.get("success"):
                            print(f"\n✓ Screenshot: {response.get('output')}\n")
                        else:
                            print(f"\n✗ Error: {response.get('error')}\n")
                    elif choice == "5":
                        self.check_model_status()
                    elif choice == "6":
                        self.open_web_ui()
                    elif choice == "7":
                        print("\n\033[1;33mShutting down NEO...\033[0m")
                        self.is_running = False
                    else:
                        print("\033[1;31m✗ Invalid option\033[0m\n")
                
                except KeyboardInterrupt:
                    print("\n\n\033[1;33mShutting down NEO...\033[0m")
                    self.is_running = False
                except Exception as e:
                    print(f"\033[1;31m✗ Error:\033[0m {str(e)}\n")
        
        except Exception as e:
            print(f"\033[1;31m✗ Fatal Error:\033[0m {str(e)}")
            sys.exit(1)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="NEO - Neural Execution Operator (Neo-like AI Assistant)"
    )
    parser.add_argument(
        "--socket",
        default=os.path.expanduser("~/.neo/neo_ai.sock"),
        help="Path to NEO daemon socket"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Web UI port (default: 8765)"
    )
    parser.add_argument(
        "--web-only",
        action="store_true",
        help="Launch web UI only (no CLI)"
    )
    
    args = parser.parse_args()
    
    # Create UI instance
    ui = NeoUI(socket_path=args.socket, web_port=args.port)
    
    # Run interactive mode
    ui.run()


if __name__ == "__main__":
    main()
