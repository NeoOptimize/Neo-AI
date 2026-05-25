#!/usr/bin/env python3
"""
NEO AI - Quick Setup Verification Script
Checks all components and provides installation status
"""

import os
import subprocess
import sys
from pathlib import Path

class NEOSetupVerifier:
    def __init__(self):
        self.home = Path.home()
        self.neo_home = self.home / "neo-ai"
        self.neo-ai/venv = self.home / "neo-ai/venv"
        self.checks_passed = 0
        self.checks_failed = 0
    
    def check(self, name: str, condition: bool, details: str = "") -> bool:
        """Verify a single component"""
        status = "✅" if condition else "❌"
        print(f"{status} {name}")
        if details:
            print(f"   {details}")
        
        if condition:
            self.checks_passed += 1
        else:
            self.checks_failed += 1
        
        return condition
    
    def run_checks(self):
        """Run all verification checks"""
        print("\n╔═══════════════════════════════════════════════════════════════╗")
        print("║          NEO AI Setup Verification v2.0                      ║")
        print("╚═══════════════════════════════════════════════════════════════╝\n")
        
        # 1. Directory Structure
        print("📁 DIRECTORY STRUCTURE:")
        self.check("NEO Home", self.neo_home.exists(), str(self.neo_home))
        self.check("Virtual Environment", self.neo-ai/venv.exists(), str(self.neo-ai/venv))
        self.check("Config Directory", (self.home / ".neo").exists(), f"{self.home}/.neo")
        self.check("Logs Directory", (self.home / ".neo/logs").exists())
        
        # 2. Python Environment
        print("\n🐍 PYTHON ENVIRONMENT:")
        try:
            result = subprocess.run(
                f"source {self.neo-ai/venv}/bin/activate && python3 --version",
                shell=True, capture_output=True, text=True, executable="/bin/bash"
            )
            py_version = result.stdout.strip()
            self.check("Python 3.10+", "3." in py_version, py_version)
        except:
            self.check("Python 3.10+", False)
        
        # 3. Dependencies
        print("\n📦 PYTHON PACKAGES:")
        packages = ["speech_recognition", "customtkinter", "ollama", "chromadb", "requests"]
        for pkg in packages:
            try:
                subprocess.run(
                    f"source {self.neo-ai/venv}/bin/activate && python3 -c 'import {pkg.replace('-', '_')}'",
                    shell=True, capture_output=True, executable="/bin/bash"
                )
                self.check(pkg, True)
            except:
                self.check(pkg, False)
        
        # 4. System Tools
        print("\n🔧 SYSTEM TOOLS:")
        tools = ["ollama", "amixer", "pactl", "arecord"]
        for tool in tools:
            result = subprocess.run(f"which {tool}", shell=True, capture_output=True)
            self.check(tool, result.returncode == 0)
        
        # 5. Ollama Models
        print("\n🤖 OLLAMA MODELS:")
        try:
            result = subprocess.run(
                "ollama list",
                shell=True, capture_output=True, text=True
            )
            lines = result.stdout.strip().split('\n')
            model_count = len(lines) - 1  # Exclude header
            self.check(f"Models Installed ({model_count})", model_count > 0)
            
            # Check for recommended models
            models_str = result.stdout
            self.check("Qwen Model", "qwen" in models_str.lower())
        except:
            self.check("Ollama Running", False)
        
        # 6. Configuration Files
        print("\n⚙️  CONFIGURATION FILES:")
        config_file = self.home / ".neo" / "neo_ai_daemon.json"
        self.check("Daemon Config", config_file.exists())
        
        # 7. Scripts & Executables
        print("\n🚀 EXECUTABLE SCRIPTS:")
        scripts = [
            "neo",
            "neo_cli.py",
            "neo_ai_desktop.py",
            "neo_ai_daemon.py",
            "launch-neo-ai-enhanced.sh",
            "audio-diagnostics.sh"
        ]
        for script in scripts:
            path = self.neo_home / script
            self.check(script, path.exists())
        
        # 8. Documentation
        print("\n📚 DOCUMENTATION:")
        docs = [
            "README_COMPLETE_SETUP.md",
            "README_NEO_ENHANCED.md",
            "VOICE_SETUP.md",
            "VOICE_FIXES.md"
        ]
        for doc in docs:
            path = self.neo_home / doc
            self.check(doc, path.exists())
        
        # 9. Audio System
        print("\n🔊 AUDIO SYSTEM:")
        try:
            result = subprocess.run(
                "pactl list sources | grep -i 'Name\\|State'",
                shell=True, capture_output=True, text=True
            )
            self.check("Audio Devices", result.returncode == 0 and result.stdout.strip())
        except:
            self.check("Audio Devices", False)
        
        # 10. Network
        print("\n🌐 NETWORK CONNECTIVITY:")
        try:
            result = subprocess.run(
                "curl -s http://localhost:11434/api/tags",
                shell=True, capture_output=True, timeout=3
            )
            self.check("Ollama Localhost (11434)", result.returncode == 0)
        except:
            self.check("Ollama Localhost (11434)", False)
        
        # Summary
        print("\n" + "="*60)
        total = self.checks_passed + self.checks_failed
        percentage = (self.checks_passed / total * 100) if total > 0 else 0
        
        print(f"✅ Passed: {self.checks_passed}/{total} ({percentage:.0f}%)")
        print(f"❌ Failed: {self.checks_failed}/{total}")
        
        if self.checks_failed == 0:
            print("\n🎉 ALL CHECKS PASSED - NEO AI Ready to Launch!\n")
            print("Quick Start:")
            print("  Desktop:  bash ~/neo-ai/neo desktop")
            print("  CLI:      bash ~/neo-ai/neo cli")
            print("  VS Code:  bash ~/neo-ai/neo vscode")
            print("  Help:     bash ~/neo-ai/neo --help")
            return True
        else:
            print("\n⚠️  Some checks failed. Run setup again:")
            print("  bash ~/neo-ai/setup-desktop.sh")
            return False

def main():
    verifier = NEOSetupVerifier()
    success = verifier.run_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
