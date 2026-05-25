#!/usr/bin/env python3
# NEO AI Computer Control Demonstration
# Shows OpenClaw-like capabilities

import sys
import os
sys.path.insert(0, os.path.expanduser("~/neo-ai"))

from tools_v2 import NEOToolsV2

def main():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              N.E.O AI - Computer Control Demo               ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print("")

    print("🔧 Testing NEO AI Computer Control Capabilities...")
    print("")

    # Test System Information
    print("1. Testing System Information")
    result = NEOToolsV2.get_system_info()
    print(f"   System Info: {result.output[:200]}...")
    print("   ✅ System monitoring working" if result.success else "   ❌ System monitoring failed")
    print("")

    # Test File Operations
    print("2. Testing File Operations")
    test_file = '/tmp/neo_test.txt'
    result = NEOToolsV2.write_file(test_file, 'Hello from NEO AI!')
    print(f"   Write file: {result.output}")
    print("   ✅ File writing working" if result.success else "   ❌ File writing failed")

    result = NEOToolsV2.read_file(test_file)
    print(f"   Read file: {result.output[:50]}...")
    print("   ✅ File reading working" if result.success else "   ❌ File reading failed")

    result = NEOToolsV2.list_dir('/tmp')
    items = len(result.output.split('\n'))
    print(f"   List dir (/tmp): {items} items")
    print("   ✅ Directory listing working" if result.success else "   ❌ Directory listing failed")
    print("")

    # Test Process Management
    print("3. Testing Process Management")
    result = NEOToolsV2.list_processes()
    lines = result.output.split('\n')[:5]
    print("   Top 5 processes:")
    for line in lines:
        if line.strip():
            print(f"     {line}")
    print("   ✅ Process listing working" if result.success else "   ❌ Process listing failed")
    print("")

    # Test Browser Control
    print("4. Testing Browser Control")
    result = NEOToolsV2.browser_control('search', text='NEO AI computer control')
    print(f"   Browser search: {result.output}")
    print("   ✅ Browser control working" if result.success else "   ❌ Browser control failed")
    print("")

    # Test System Control
    print("5. Testing System Control")
    result = NEOToolsV2.system_control('screenshot')
    print(f"   Screenshot: {result.output}")
    print("   ✅ System control working" if result.success else "   ❌ System control failed")
    print("")

    print("✅ All Computer Control Tests Completed!")
    print("")
    print("🚀 Your NEO AI can now:")
    print("   • Control system volume and take screenshots")
    print("   • Open applications and websites")
    print("   • Manage files and directories")
    print("   • Monitor system performance")
    print("   • List and manage running processes")
    print("   • Execute shell commands")
    print("   • Perform security scans")
    print("")
    print("🎯 Launch with: bash ~/neo-ai/launch-neo-ai-enhanced.sh")

if __name__ == "__main__":
    main()