#!/usr/bin/env python3
"""
Neo AI v1.1.0 - Quick Integration Verification
Fast verification of integration without heavy imports
"""

import sys
import os
from pathlib import Path

def main():
    """Run quick integration checks."""
    print("\n" + "="*70)
    print("NEO AI v1.1.0 - INTEGRATION VERIFICATION")
    print("="*70 + "\n")
    
    base_dir = Path(__file__).parent
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Official repo components
    print("1. Checking Official Repository Components...")
    required_files = {
        'src/mcp_protocol/core.py': 'MCP Core',
        'src/mcp_protocol/__init__.py': 'MCP Init',
        'src/mcp_protocol/registry.py': 'MCP Registry',
        'src/approval_handler.py': 'Approval Handler',
        'src/token_manager.py': 'Token Manager',
        'src/terminal_ui.py': 'Terminal UI',
    }
    
    for filepath, name in required_files.items():
        full_path = base_dir / filepath
        if full_path.exists():
            print(f"   ✅ {name}: {filepath}")
            tests_passed += 1
        else:
            print(f"   ❌ {name}: {filepath} - NOT FOUND")
            tests_failed += 1
    
    # Test 2: Local project components  
    print("\n2. Checking Local Neo-Assistant Components...")
    local_files = {
        'neo_ai_daemon.py': 'Original Daemon',
        'neo_ai_daemon_v11.py': 'Enhanced Daemon v1.1',
        'tools_v2.py': '31 Computer Operations',
        'neo_ai_client.py': 'Client Library',
        'vscode-extension/package.json': 'VS Code Extension',
    }
    
    for filepath, name in local_files.items():
        full_path = base_dir / filepath
        if full_path.exists():
            print(f"   ✅ {name}: {filepath}")
            tests_passed += 1
        else:
            print(f"   ❌ {name}: {filepath} - NOT FOUND")
            tests_failed += 1
    
    # Test 3: Configuration
    print("\n3. Checking Configuration Files...")
    config_files = {
        'config/config.yaml.example': 'Config Template',
        'config/PrePromt.md': 'Pre-prompt Guide',
        'requirements_unified.txt': 'Unified Requirements',
    }
    
    for filepath, name in config_files.items():
        full_path = base_dir / filepath
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"   ✅ {name}: {filepath} ({size} bytes)")
            tests_passed += 1
        else:
            print(f"   ❌ {name}: {filepath} - NOT FOUND")
            tests_failed += 1
    
    # Test 4: Unified entry points
    print("\n4. Checking Unified Entry Points...")
    entry_points = {
        'main_unified.py': 'Unified Main',
        'main_official.py': 'Official Main',
        'deploy-neo.sh': 'Deployment Script',
    }
    
    for filepath, name in entry_points.items():
        full_path = base_dir / filepath
        if full_path.exists():
            print(f"   ✅ {name}: {filepath}")
            tests_passed += 1
        else:
            print(f"   ⚠️  {name}: {filepath} - OPTIONAL")
    
    # Test 5: Documentation
    print("\n5. Checking Documentation...")
    docs = {
        'MERGE_INTEGRATION.md': 'Integration Plan',
        'DEPLOYMENT_GUIDE.md': 'Deployment Guide',
        'VSCODE_SETUP_GUIDE.md': 'VS Code Setup',
        'OPERATIONS_REFERENCE.md': 'Operations Reference',
        'README_DEPLOYMENT.md': 'Deployment README',
    }
    
    for filepath, name in docs.items():
        full_path = base_dir / filepath
        if full_path.exists():
            size = full_path.stat().st_size
            lines = len(open(full_path).readlines())
            print(f"   ✅ {name}: {lines} lines")
            tests_passed += 1
        else:
            print(f"   ❌ {name}: NOT FOUND")
            tests_failed += 1
    
    # Test 6: Python environment
    print("\n6. Checking Python Environment...")
    try:
        import yaml
        print(f"   ✅ PyYAML available")
        tests_passed += 1
    except ImportError:
        print(f"   ❌ PyYAML not installed")
        tests_failed += 1
    
    try:
        import prompt_toolkit
        print(f"   ✅ prompt_toolkit available")
        tests_passed += 1
    except ImportError:
        print(f"   ⚠️  prompt_toolkit not installed (terminal UI will be disabled)")
    
    try:
        import pygments
        print(f"   ✅ pygments available")
        tests_passed += 1
    except ImportError:
        print(f"   ⚠️  pygments not installed (syntax highlighting disabled)")
    
    # Test 7: File size summary
    print("\n7. Integration Size Summary...")
    mcp_dir = base_dir / 'src' / 'mcp_protocol'
    if mcp_dir.exists():
        mcp_files = list(mcp_dir.rglob('*.py'))
        mcp_size = sum(f.stat().st_size for f in mcp_files if f.is_file())
        print(f"   MCP Protocol: {len(mcp_files)} files, {mcp_size / 1024:.1f} KB")
        tests_passed += 1
    
    src_dir = base_dir / 'src'
    if src_dir.exists():
        src_files = list(src_dir.glob('*.py'))
        src_size = sum(f.stat().st_size for f in src_files if f.is_file())
        print(f"   src/ Components: {len(src_files)} files, {src_size / 1024:.1f} KB")
        tests_passed += 1
    
    # Summary
    print("\n" + "="*70)
    print("INTEGRATION VERIFICATION SUMMARY")
    print("="*70)
    print(f"✅ Checks Passed: {tests_passed}")
    print(f"❌ Checks Failed: {tests_failed}")
    
    if tests_failed == 0:
        print("\n🎉 INTEGRATION SUCCESSFUL - All components present!")
        print("\nNext Steps:")
        print("1. Install dependencies: pip install -r requirements_unified.txt")
        print("2. Start daemon: python neo_ai_daemon_v11.py")
        print("3. Test in VS Code: code --install-extension vscode-extension/neo.neo-ai-assistant-2.0.0.vsix")
        return 0
    else:
        print(f"\n⚠️  {tests_failed} issue(s) found - review above")
        return 1

if __name__ == '__main__':
    sys.exit(main())
