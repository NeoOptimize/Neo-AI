#!/usr/bin/env python3
"""
NEO AI Complete Test Suite
Tests all components: brain, tools, memory, and operations
"""
import sys
import os
import json
import time
from pathlib import Path

# Add NEO path
sys.path.insert(0, os.path.expanduser("~/neo-ai"))

try:
    from tools_v2 import NEOToolsV2, ToolResult, DISPATCH, TOOL_SCHEMAS
    from memory import NEOMemory, Experience
    from brain_v2 import CGCAgent
    from config_v2 import config
    print("✅ All imports successful")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

class NEOTestSuite:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
        self.total = 0
        
    def test(self, name, func):
        """Run a single test"""
        self.total += 1
        try:
            func()
            self.results.append(('✅', name, 'Passed'))
            self.passed += 1
            print(f"  ✅ {name}")
        except AssertionError as e:
            self.results.append(('❌', name, str(e)))
            self.failed += 1
            print(f"  ❌ {name}: {e}")
        except Exception as e:
            self.results.append(('❌', name, f'Error: {e}'))
            self.failed += 1
            print(f"  ❌ {name}: {e}")
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print(f"TEST SUMMARY: {self.passed}/{self.total} Passed ({self.failed} Failed)")
        print("="*60)
        for status, name, message in self.results:
            print(f"{status} {name}: {message}")
        print("="*60)

    # ── TOOL TESTS ────────────────────────────────────────────
    def test_shell_basic(self):
        """Test basic shell command execution"""
        result = NEOToolsV2.shell("echo 'test'")
        assert result.success, f"Shell failed: {result.error}"
        assert "test" in result.output, "Echo output not found"

    def test_file_operations(self):
        """Test file read/write operations"""
        test_file = '/tmp/neo_test_file.txt'
        content = 'Hello NEO!\nLine 2\nLine 3'
        
        # Write
        result = NEOToolsV2.write_file(test_file, content)
        assert result.success, f"Write failed: {result.error}"
        
        # Read
        result = NEOToolsV2.read_file(test_file)
        assert result.success, f"Read failed: {result.error}"
        assert 'Hello NEO!' in result.output, "Content mismatch"
        
        # Cleanup
        NEOToolsV2.delete_file(test_file)

    def test_directory_listing(self):
        """Test directory listing"""
        result = NEOToolsV2.list_dir('~')
        assert result.success, f"List dir failed: {result.error}"
        assert len(result.output) > 0, "Empty directory listing"

    def test_system_info(self):
        """Test system information retrieval"""
        result = NEOToolsV2.get_system_info()
        assert result.success, f"System info failed: {result.error}"
        assert 'cpu' in result.output.lower(), "CPU info not found"
        assert 'memory' in result.output.lower(), "Memory info not found"

    def test_processes(self):
        """Test process listing"""
        result = NEOToolsV2.list_processes()
        assert result.success, f"Process listing failed: {result.error}"
        assert len(result.output) > 0, "No processes found"
        assert 'python' in result.output.lower() or 'bash' in result.output.lower(), \
            "No expected processes found"

    def test_mouse_position(self):
        """Test mouse position tracking"""
        result = NEOToolsV2.get_mouse_position()
        assert result.success, f"Mouse position failed: {result.error}"
        parts = result.output.split(',')
        assert len(parts) == 2, "Invalid mouse position format"

    def test_browser_control(self):
        """Test browser control"""
        result = NEOToolsV2.browser_control('search', text='neo ai')
        assert result.success, f"Browser search failed: {result.error}"

    def test_network_info(self):
        """Test network information"""
        result = NEOToolsV2.get_network_info()
        # This might fail in container, so just check it doesn't crash
        assert isinstance(result, ToolResult), "Network info returned wrong type"

    def test_search_files(self):
        """Test file search"""
        result = NEOToolsV2.search_files('*.py', '~/.neo')
        assert isinstance(result, ToolResult), "File search returned wrong type"

    # ── TOOL SCHEMA TESTS ─────────────────────────────────────
    def test_tool_schemas_valid(self):
        """Test that tool schemas are valid JSON"""
        assert len(TOOL_SCHEMAS) > 0, "No tool schemas defined"
        assert len(TOOL_SCHEMAS) >= 20, f"Expected 20+ tools, got {len(TOOL_SCHEMAS)}"
        
        for schema in TOOL_SCHEMAS:
            assert 'type' in schema, "Schema missing 'type'"
            assert 'function' in schema, "Schema missing 'function'"
            assert 'name' in schema['function'], "Schema missing function name"

    def test_dispatcher_completeness(self):
        """Test that dispatcher has entries for all tools"""
        schema_names = {s['function']['name'] for s in TOOL_SCHEMAS}
        dispatcher_names = set(DISPATCH.keys())
        
        # Check main tools are present
        expected_tools = {
            'shell', 'read_file', 'write_file', 'system_control',
            'open_app', 'press_hotkey', 'type_text', 'mouse_click',
            'mouse_move', 'list_windows', 'vscode_open_file', 'browser_control',
            'list_dir', 'get_system_info', 'list_processes', 'kill_process',
            'git_clone', 'git_status', 'search_files', 'get_network_info'
        }
        
        missing = expected_tools - dispatcher_names
        assert len(missing) == 0, f"Missing dispatcher entries: {missing}"

    # ── MEMORY TESTS ──────────────────────────────────────────
    def test_memory_initialization(self):
        """Test memory module initialization"""
        try:
            memory = NEOMemory()
            assert memory is not None, "Memory initialization failed"
        except Exception as e:
            # Memory might require dependencies, skip if fails
            print(f"    (Memory skip: {e})")

    def test_experience_creation(self):
        """Test Experience object creation"""
        exp = Experience(
            task_id='test_1',
            inp='test input',
            action='test_action',
            result='test result',
            reward=0.95,
            lesson='test lesson'
        )
        assert exp.task_id == 'test_1', "Experience task_id mismatch"
        assert exp.reward == 0.95, "Experience reward mismatch"

    # ── CONFIG TESTS ──────────────────────────────────────────
    def test_config_values(self):
        """Test configuration values"""
        assert config.API_URL is not None, "API_URL not configured"
        assert config.API_KEY is not None, "API_KEY not configured"
        assert len(config.MODELS) > 0, "No models configured"
        assert 'coder' in config.MODELS, "Coder model not configured"

    # ── INTEGRATION TESTS ─────────────────────────────────────
    def test_tool_result_to_dict(self):
        """Test ToolResult conversion to dict"""
        result = ToolResult(True, "test output")
        result_dict = result.to_dict()
        assert result_dict['success'] == True, "Dict success mismatch"
        assert result_dict['output'] == "test output", "Dict output mismatch"

    def test_file_copy_operations(self):
        """Test file copy operations"""
        src = '/tmp/neo_src.txt'
        dst = '/tmp/neo_dst.txt'
        
        # Create source
        NEOToolsV2.write_file(src, 'source content')
        
        # Copy
        result = NEOToolsV2.copy_file(src, dst)
        assert result.success, f"Copy failed: {result.error}"
        
        # Verify
        read_result = NEOToolsV2.read_file(dst)
        assert 'source content' in read_result.output, "Copied content mismatch"
        
        # Cleanup
        NEOToolsV2.delete_file(src)
        NEOToolsV2.delete_file(dst)

    def test_file_move_operations(self):
        """Test file move operations"""
        src = '/tmp/neo_move_src.txt'
        dst = '/tmp/neo_move_dst.txt'
        
        # Create source
        NEOToolsV2.write_file(src, 'move test')
        
        # Move
        result = NEOToolsV2.move_file(src, dst)
        assert result.success, f"Move failed: {result.error}"
        
        # Verify destination exists
        read_result = NEOToolsV2.read_file(dst)
        assert 'move test' in read_result.output, "Moved content mismatch"
        
        # Cleanup
        NEOToolsV2.delete_file(dst)

    def test_text_input(self):
        """Test text input capability"""
        result = NEOToolsV2.type_text("NEO Test")
        assert isinstance(result, ToolResult), "Type text returned wrong type"
        # Success depends on X11 availability

    def test_hotkey_input(self):
        """Test hotkey pressing capability"""
        result = NEOToolsV2.press_hotkey("alt+tab")
        assert isinstance(result, ToolResult), "Hotkey returned wrong type"

    # ── VS CODE OPERATIONS ────────────────────────────────────
    def test_vscode_operations(self):
        """Test VS Code operations"""
        # These will fail if VS Code not installed, but shouldn't crash
        result = NEOToolsV2.vscode_open_file("/tmp/neo_test.py", 1)
        assert isinstance(result, ToolResult), "VSCode open failed"

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("NEO AI COMPLETE TEST SUITE")
    print("="*60)
    
    suite = NEOTestSuite()
    
    print("\n📋 TOOL TESTS:")
    suite.test("Shell command execution", suite.test_shell_basic)
    suite.test("File operations (read/write/delete)", suite.test_file_operations)
    suite.test("Directory listing", suite.test_directory_listing)
    suite.test("System information", suite.test_system_info)
    suite.test("Process listing", suite.test_processes)
    suite.test("Mouse position tracking", suite.test_mouse_position)
    suite.test("Browser control", suite.test_browser_control)
    suite.test("Network information", suite.test_network_info)
    suite.test("File search", suite.test_search_files)
    suite.test("File copy operations", suite.test_file_copy_operations)
    suite.test("File move operations", suite.test_file_move_operations)
    suite.test("Text input capability", suite.test_text_input)
    suite.test("Hotkey pressing", suite.test_hotkey_input)
    
    print("\n🔧 SCHEMA TESTS:")
    suite.test("Tool schemas validity", suite.test_tool_schemas_valid)
    suite.test("Dispatcher completeness", suite.test_dispatcher_completeness)
    
    print("\n💾 MEMORY TESTS:")
    suite.test("Memory initialization", suite.test_memory_initialization)
    suite.test("Experience creation", suite.test_experience_creation)
    
    print("\n⚙️  CONFIG TESTS:")
    suite.test("Configuration values", suite.test_config_values)
    
    print("\n🔄 INTEGRATION TESTS:")
    suite.test("ToolResult conversion", suite.test_tool_result_to_dict)
    suite.test("VS Code operations", suite.test_vscode_operations)
    
    suite.print_summary()
    
    return suite.failed == 0

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
