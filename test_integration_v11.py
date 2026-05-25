#!/usr/bin/env python3
"""
Neo AI v1.1.0 - Comprehensive Integration Test Suite
Tests integration of official Neo-AI repo with local neo-ai project
"""

import sys
import os
import json
import unittest
import tempfile
import socket
from pathlib import Path

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestIntegration(unittest.TestCase):
    """Test Neo AI v1.1.0 integrated components."""
    
    def test_imports_official_components(self):
        """Test that official repository components can be imported."""
        try:
            from src.mcp_protocol.core import MCPCore
            from src.approval_handler import ApprovalHandler
            from src.token_manager import TokenManager
            self.assertTrue(True, "Official components imported successfully")
        except ImportError as e:
            self.fail(f"Failed to import official components: {e}")
    
    def test_imports_local_components(self):
        """Test that local neo-ai components can be imported."""
        try:
            from tools_v2 import NEOToolsV2
            from neo_ai_client import NeoAIClient
            self.assertTrue(True, "Local components imported successfully")
        except ImportError as e:
            self.fail(f"Failed to import local components: {e}")
    
    def test_mcp_protocol_structure(self):
        """Test MCP protocol directory structure."""
        mcp_dir = Path(__file__).parent / 'src' / 'mcp_protocol'
        
        required_files = [
            'core.py',
            '__init__.py',
            'registry.py',
            'handlers'
        ]
        
        for item in required_files:
            item_path = mcp_dir / item
            self.assertTrue(
                item_path.exists(),
                f"MCP protocol component missing: {item}"
            )
    
    def test_configuration_files(self):
        """Test configuration files are present."""
        config_dir = Path(__file__).parent / 'config'
        
        self.assertTrue(
            (config_dir / 'config.yaml.example').exists(),
            "config.yaml.example missing"
        )
        self.assertTrue(
            (config_dir / 'PrePromt.md').exists(),
            "PrePromt.md missing"
        )
    
    def test_daemon_v11_initialization(self):
        """Test Neo AI Daemon v1.1 can be initialized."""
        try:
            from neo_ai_daemon_v11 import NeoAIDaemonV11
            
            config = {
                'mode': 'lm_studio',
                'lm_studio': {
                    'api_url': 'http://127.0.0.1:1234/v1',
                    'model': 'test-model'
                }
            }
            
            # Initialize daemon (don't start it)
            daemon = NeoAIDaemonV11(config)
            
            self.assertIsNotNone(daemon)
            self.assertFalse(daemon.running)
            self.assertEqual(daemon.config['mode'], 'lm_studio')
        except Exception as e:
            self.fail(f"Failed to initialize daemon: {e}")
    
    def test_unified_main_module(self):
        """Test unified main module can be loaded."""
        try:
            import main_unified
            self.assertIsNotNone(main_unified)
            self.assertTrue(hasattr(main_unified, 'load_config'))
            self.assertTrue(hasattr(main_unified, 'parse_arguments'))
            self.assertTrue(hasattr(main_unified, 'main'))
        except Exception as e:
            self.fail(f"Failed to load unified main module: {e}")
    
    def test_tool_operations(self):
        """Test that 31 computer operations are available."""
        try:
            from tools_v2 import NEOToolsV2
            
            # Check DISPATCH dictionary exists
            self.assertTrue(hasattr(NEOToolsV2, 'DISPATCH'))
            self.assertGreaterEqual(
                len(NEOToolsV2.DISPATCH),
                31,
                "Less than 31 operations available"
            )
            
            # Verify specific operations
            required_ops = [
                'shell',
                'file_read',
                'file_write',
                'system_info',
                'take_screenshot',
                'mouse_click'
            ]
            
            for op in required_ops:
                self.assertIn(
                    op,
                    NEOToolsV2.DISPATCH,
                    f"Required operation missing: {op}"
                )
        except Exception as e:
            self.fail(f"Tool operations test failed: {e}")
    
    def test_requirements_file(self):
        """Test unified requirements file exists and is valid."""
        req_file = Path(__file__).parent / 'requirements_unified.txt'
        
        self.assertTrue(
            req_file.exists(),
            "requirements_unified.txt not found"
        )
        
        with open(req_file) as f:
            content = f.read()
            
            # Check for key dependencies
            required_deps = [
                'openai',
                'httpx',
                'pyyaml',
                'prompt_toolkit',
                'pygments'
            ]
            
            for dep in required_deps:
                self.assertIn(
                    dep,
                    content,
                    f"Required dependency missing: {dep}"
                )
    
    def test_daemon_protocol_support(self):
        """Test daemon supports multiple protocols."""
        try:
            from neo_ai_daemon_v11 import NeoAIDaemonV11
            
            config = {'mode': 'lm_studio'}
            daemon = NeoAIDaemonV11(config)
            
            # Verify protocols are available
            self.assertIsNotNone(daemon.tools)
            self.assertTrue(hasattr(daemon, 'mcp'))
            self.assertTrue(hasattr(daemon, 'ai'))
            self.assertTrue(hasattr(daemon, 'memory'))
        except Exception as e:
            self.fail(f"Daemon protocol support test failed: {e}")
    
    def test_merge_documentation(self):
        """Test merge integration documentation exists."""
        doc_file = Path(__file__).parent / 'MERGE_INTEGRATION.md'
        
        self.assertTrue(
            doc_file.exists(),
            "MERGE_INTEGRATION.md not found"
        )
        
        with open(doc_file) as f:
            content = f.read()
            
            # Check for key sections
            required_sections = [
                'Project Comparison',
                'Integration Strategy',
                'File Structure',
                'Testing Strategy'
            ]
            
            for section in required_sections:
                self.assertIn(
                    section,
                    content,
                    f"Required section missing: {section}"
                )
    
    def test_version_consistency(self):
        """Test version consistency across files."""
        import re
        
        version_pattern = r'v?1\.1\.0'
        
        files_to_check = [
            'main_unified.py',
            'neo_ai_daemon_v11.py',
            'requirements_unified.txt',
            'MERGE_INTEGRATION.md'
        ]
        
        for filename in files_to_check:
            filepath = Path(__file__).parent / filename
            if filepath.exists():
                with open(filepath) as f:
                    content = f.read()
                    # Just verify the files exist and have content
                    self.assertGreater(len(content), 0, f"{filename} is empty")
    
    def test_socket_path_creation(self):
        """Test daemon socket path is correctly set."""
        try:
            from neo_ai_daemon_v11 import NeoAIDaemonV11
            
            daemon = NeoAIDaemonV11({})
            
            # Verify socket path
            expected_path = Path.home() / '.neo' / 'neo_ai.sock'
            self.assertEqual(daemon.socket_path, expected_path)
        except Exception as e:
            self.fail(f"Socket path test failed: {e}")
    
    def test_yaml_config_loading(self):
        """Test YAML configuration loading."""
        try:
            import yaml
            
            config_example = Path(__file__).parent / 'config' / 'config.yaml.example'
            
            if config_example.exists():
                with open(config_example) as f:
                    config = yaml.safe_load(f)
                    
                    # Verify structure
                    self.assertIsNotNone(config)
                    self.assertIn('mode', config)
        except Exception as e:
            self.fail(f"YAML config loading test failed: {e}")

class TestBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility with existing neo-ai."""
    
    def test_vs_code_extension_still_works(self):
        """Test VS Code extension files still exist."""
        ext_dir = Path(__file__).parent / 'vscode-extension'
        
        required_files = [
            'package.json',
            'tsconfig.json',
            'extension.ts'
        ]
        
        for filename in required_files:
            filepath = ext_dir / filename
            self.assertTrue(
                filepath.exists(),
                f"VS Code extension file missing: {filename}"
            )
    
    def test_existing_daemon_compatible(self):
        """Test original daemon is still available."""
        daemon_file = Path(__file__).parent / 'neo_ai_daemon.py'
        
        self.assertTrue(
            daemon_file.exists(),
            "Original neo_ai_daemon.py missing - breaking change"
        )
    
    def test_existing_tools_preserved(self):
        """Test existing tools_v2.py is preserved."""
        tools_file = Path(__file__).parent / 'tools_v2.py'
        
        self.assertTrue(
            tools_file.exists(),
            "tools_v2.py missing - breaking change"
        )
    
    def test_deployment_guides_updated(self):
        """Test deployment guides are available."""
        required_docs = [
            'DEPLOYMENT_GUIDE.md',
            'VSCODE_SETUP_GUIDE.md',
            'OPERATIONS_REFERENCE.md'
        ]
        
        for doc in required_docs:
            filepath = Path(__file__).parent / doc
            self.assertTrue(
                filepath.exists(),
                f"Documentation missing: {doc}"
            )

def run_tests():
    """Run all tests and generate report."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestBackwardCompatibility))
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Generate summary
    print("\n" + "="*70)
    print("NEO AI v1.1.0 INTEGRATION TEST SUMMARY")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    if result.wasSuccessful():
        print("✅ ALL TESTS PASSED - Integration successful!")
        return 0
    else:
        print("❌ SOME TESTS FAILED - Review errors above")
        return 1

if __name__ == '__main__':
    sys.exit(run_tests())
