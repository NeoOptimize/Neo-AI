#!/usr/bin/env python3
"""
Test script to verify the extension components work together
"""

import subprocess
import time
import os
import socket
import json

def test_extension_components():
    """Test that the extension components are properly set up"""
    
    print("Testing Extension Components...")
    
    # 1. Check if compiled JavaScript exists
    js_file = "/home/zenthralix/neo-ai/vscode-extension/out/extension.js"
    if os.path.exists(js_file):
        print("✅ Compiled JavaScript found")
    else:
        print("❌ Compiled JavaScript not found")
        return False
    
    # 2. Check if source map exists
    map_file = "/home/zenthralix/neo-ai/vscode-extension/out/extension.js.map"
    if os.path.exists(map_file):
        print("✅ Source map found")
    else:
        print("⚠️  Source map not found (optional)")
    
    # 3. Check if declaration file exists
    dts_file = "/home/zenthralix/neo-ai/vscode-extension/out/extension.d.ts"
    if os.path.exists(dts_file):
        print("✅ TypeScript declaration file found")
    else:
        print("❌ TypeScript declaration file not found")
        return False
    
    # 4. Check if package.json is valid
    try:
        with open("/home/zenthralix/neo-ai/vscode-extension/package.json", 'r') as f:
            pkg = json.load(f)
        if pkg.get("name") == "neo-ai-assistant":
            print("✅ Package.json is valid")
        else:
            print("❌ Package.json has incorrect name")
            return False
    except Exception as e:
        print(f"❌ Error reading package.json: {e}")
        return False
    
    # 5. Check if tsconfig.json exists
    tsconfig = "/home/zenthralix/neo-ai/vscode-extension/tsconfig.json"
    if os.path.exists(tsconfig):
        print("✅ TypeScript config found")
    else:
        print("❌ TypeScript config not found")
        return False
    
    print("\nAll basic component checks passed!")
    return True

if __name__ == "__main__":
    success = test_extension_components()
    exit(0 if success else 1)