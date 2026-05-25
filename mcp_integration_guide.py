"""
NEO-ASSISTANT + NEO-AI INTEGRATION GUIDE
========================================

This module demonstrates how to use the MCP (Machine Communication Protocol)
bridge integrated from Neo-AI into neo-ai.

Features Added:
- System Analysis (CPU, memory, disk, network, services)
- Network Operations (ping, DNS, network scanning, traceroute)
- Security Checks (user info, open ports, vulnerability scans)
- File Operations (secure read/write/append with path restrictions)
- Terminal Command Execution (with command approval workflow)
"""

import logging
from mcp_bridge import get_mcp_bridge
from mcp_config import MCP_ENABLED, MCP_AUTO_APPROVE

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# QUICK START EXAMPLES
# ============================================================================

def example_system_analysis():
    """Example: Analyze system health"""
    bridge = get_mcp_bridge(auto_approve=MCP_AUTO_APPROVE)
    
    print("\n=== System Analysis Example ===")
    result = bridge.analyze_system('full')
    
    if result['success']:
        print("System Analysis Results:")
        print(result['analysis'])
    else:
        print(f"Analysis failed: {result.get('error', 'Unknown error')}")


def example_network_operations():
    """Example: Network diagnostics"""
    bridge = get_mcp_bridge(auto_approve=True)  # Auto-approve for this example
    
    print("\n=== Network Operations Example ===")
    
    # Ping a host
    print("\n1. Ping google.com:")
    result = bridge.network_operation('ping', 'google.com')
    print(result['output'])
    
    # DNS lookup
    print("\n2. DNS lookup:")
    result = bridge.network_operation('dns', 'example.com')
    print(result['output'])


def example_security_checks():
    """Example: Security analysis"""
    bridge = get_mcp_bridge(auto_approve=True)
    
    print("\n=== Security Checks Example ===")
    
    result = bridge.security_check('full')
    if result['success']:
        print("Security Check Results:")
        print(result['output'])
    else:
        print(f"Security check failed: {result.get('error')}")


def example_file_operations():
    """Example: Safe file operations"""
    bridge = get_mcp_bridge(auto_approve=True)
    
    print("\n=== File Operations Example ===")
    
    # Read a file
    result = bridge.file_operation('read', '/etc/hostname')
    print(f"Hostname: {result['output'].strip()}")
    
    # List directory
    result = bridge.file_operation('list', '/tmp')
    print(f"\n/tmp contents: {result['output']}")


def example_terminal_command():
    """Example: Execute terminal command with approval"""
    bridge = get_mcp_bridge(auto_approve=False)  # Require approval
    
    print("\n=== Terminal Command Example ===")
    print("Executing 'uname -a' (you will be asked for approval)...")
    
    result = bridge.terminal_command('uname -a', timeout=5)
    
    if result['success']:
        print(f"Output: {result['output']}")
    else:
        print(f"Command failed: {result.get('error', 'Rejected by user')}")


def example_mcp_protocol_tags():
    """Example: Using MCP protocol tags directly"""
    bridge = get_mcp_bridge(auto_approve=True)
    
    print("\n=== MCP Protocol Tags Example ===")
    
    # Commands can be embedded with MCP tags
    commands = [
        "<mcp:terminal>whoami</mcp:terminal>",
        "<mcp:files>read:/etc/hostname</mcp:files>",
        "<mcp:analyze>quick</mcp:analyze>",
    ]
    
    for cmd in commands:
        print(f"\nProcessing: {cmd}")
        result = bridge.process_command(cmd)
        print(f"Protocol: {result.get('protocol_used')}")
        print(f"Output: {result.get('output')[:100]}...")


def example_integration_with_daemon():
    """
    Example: How to integrate MCP bridge with neo-ai daemon
    
    This shows how the daemon can use MCP functionality:
    """
    
    print("\n=== Integration with Neo-Assistant Daemon ===")
    print("""
    In neo_ai_daemon.py or your daemon code, add:
    
    from mcp_bridge import get_mcp_bridge
    from mcp_config import MCP_ENABLED, MCP_AUTO_APPROVE
    
    class NEODaemonWithMCP:
        def __init__(self):
            if MCP_ENABLED:
                self.mcp_bridge = get_mcp_bridge(auto_approve=MCP_AUTO_APPROVE)
        
        def handle_command(self, command: dict):
            # Check if command uses MCP protocols
            if '<mcp:' in command.get('text', ''):
                result = self.mcp_bridge.process_command(command['text'])
                return result
            
            # Otherwise use existing daemon logic
            return self.handle_regular_command(command)
    
    # In socket handler:
    def socket_handler(client_socket):
        data = client_socket.recv(4096)
        command = json.loads(data)
        
        # Use MCP bridge
        result = mcp_bridge.process_command(command.get('text', ''))
        client_socket.send(json.dumps(result).encode())
    """)


# ============================================================================
# DAEMON INTEGRATION TEMPLATE
# ============================================================================

DAEMON_INTEGRATION_TEMPLATE = """
# Add to your daemon file (e.g., neo_ai_daemon.py)

from mcp_bridge import get_mcp_bridge
from mcp_config import MCP_ENABLED, MCP_AUTO_APPROVE

class NEOAIDaemon:
    def __init__(self, config):
        self.config = config
        
        # Initialize MCP bridge if enabled
        if MCP_ENABLED:
            self.mcp_bridge = get_mcp_bridge(
                auto_approve=MCP_AUTO_APPROVE,
                log_dir=config.get('log_dir')
            )
            logger.info("MCP Protocol bridge initialized")
        else:
            self.mcp_bridge = None
    
    def process_ai_response(self, response: str) -> str:
        \"\"\"
        Process AI response that might contain MCP protocol commands
        \"\"\"
        if not self.mcp_bridge:
            return response
        
        # Check if response contains MCP protocol tags
        if '<mcp:' in response:
            result = self.mcp_bridge.process_command(response)
            return result.get('output', response)
        
        return response
    
    def analyze_system(self):
        \"\"\"Get full system analysis for AI context\"\"\"
        if not self.mcp_bridge:
            return None
        
        return self.mcp_bridge.analyze_system('full')
    
    def check_security(self):
        \"\"\"Run security checks\"\"\"
        if not self.mcp_bridge:
            return None
        
        return self.mcp_bridge.security_check('full')
"""


# ============================================================================
# CLI EXAMPLES
# ============================================================================

def show_available_protocols():
    """Show available MCP protocol handlers"""
    bridge = get_mcp_bridge()
    protocols = bridge.get_available_protocols()
    
    print("\nAvailable MCP Protocol Handlers:")
    for protocol in protocols:
        print(f"  - {protocol}")


def show_command_history():
    """Show recent command execution history"""
    bridge = get_mcp_bridge()
    history = bridge.get_command_history(limit=10)
    
    print("\nRecent Command History (last 10):")
    for i, cmd in enumerate(history, 1):
        print(f"\n{i}. Protocol: {cmd['protocol']}")
        print(f"   Command: {cmd['command'][:60]}...")
        print(f"   Success: {cmd['success']}")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║   NEO-ASSISTANT + NEO-AI MCP PROTOCOL INTEGRATION EXAMPLES   ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    if not MCP_ENABLED:
        print("⚠️  MCP Protocol is disabled. Set MCP_ENABLED=True in mcp_config.py")
        exit(1)
    
    print(f"MCP Auto-Approve: {MCP_AUTO_APPROVE}")
    print()
    
    # Run examples
    try:
        print("1. Showing available protocols...")
        show_available_protocols()
        
        print("\n2. System Analysis...")
        example_system_analysis()
        
        print("\n3. Network Operations...")
        example_network_operations()
        
        print("\n4. Security Checks...")
        example_security_checks()
        
        print("\n5. File Operations...")
        example_file_operations()
        
        print("\n6. Command History...")
        show_command_history()
        
        print("\n✅ Integration examples completed!")
        
    except Exception as e:
        logger.error(f"Error running examples: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
