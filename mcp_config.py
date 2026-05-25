"""
Neo-Assistant + Neo-AI MCP Configuration
Extension to existing config system for MCP protocol support
"""

# MCP Protocol Settings
MCP_ENABLED = True
MCP_AUTO_APPROVE = False  # Require user approval for system commands

# MCP Protocol Handler Configuration
MCP_HANDLERS = {
    'terminal': {
        'enabled': True,
        'timeout': 30,
        'safe_mode': True,  # Restrict dangerous commands
        'dangerous_patterns': [
            'rm -rf /',
            'dd if=/dev/zero',
            'mkfs',
            'format C:',
            ':(){ :|: & };:',  # Forkbomb
            'curl.*|.*bash',  # Remote code execution
        ]
    },
    'files': {
        'enabled': True,
        'allowed_paths': [
            '/home',
            '/tmp',
            '/var/tmp',
            # Add paths as needed
        ],
        'blocked_paths': [
            '/root',
            '/etc/shadow',
            '/sys',
            '/proc/kcore',
        ]
    },
    'analyze': {
        'enabled': True,
        'check_interval': 5,  # Seconds between system checks
        'thresholds': {
            'cpu_warning': 80,
            'memory_warning': 85,
            'disk_warning': 90,
        }
    },
    'network': {
        'enabled': True,
        'allow_external': False,  # Prevent external network scans
        'timeout': 10,
        'max_scan_hosts': 256,
    },
    'security': {
        'enabled': True,
        'scan_interval': 3600,  # 1 hour
        'check_vulnerabilities': True,
        'check_firewall': True,
    }
}

# Approval Workflow Configuration
APPROVAL_CONFIG = {
    'require_approval': not MCP_AUTO_APPROVE,
    'approval_timeout': 30,  # Seconds to wait for user approval
    'log_approvals': True,
    'approval_log_path': '~/.neo/approvals.log',
}

# Logging Configuration
MCP_LOGGING = {
    'enabled': True,
    'log_level': 'INFO',
    'log_dir': '~/.neo/logs',
    'log_file': 'mcp_bridge.log',
    'max_log_size': 10485760,  # 10MB
    'backup_count': 5,
}

# Command History Configuration
COMMAND_HISTORY = {
    'enabled': True,
    'max_history': 1000,
    'history_file': '~/.neo/command_history.json',
    'save_frequency': 50,  # Save after N commands
}
