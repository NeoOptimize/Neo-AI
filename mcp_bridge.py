"""
MCP Protocol Bridge for NEO v3.0
Bridges Neo-AI's MCP Protocol system with the Neo backend.
Provides direct command execution fallback when MCP handlers are unavailable.
"""

import logging
import re
import subprocess
import shlex
from typing import Dict, Any, Optional, List

logger = logging.getLogger("neo.mcp_bridge")

# Try to load the full MCP protocol system
_MCP_FULL = False
try:
    from mcp_protocol.core import MCPProtocol
    from mcp_protocol.registry import ProtocolRegistry
    _mcp_instance = MCPProtocol()
    _MCP_FULL = True
    logger.info("MCP Protocol system loaded (full handler chain)")
except Exception as e:
    _mcp_instance = None
    logger.warning(f"MCP Protocol system unavailable: {e} — using direct execution fallback")


class MCPBridge:
    """
    Integrates Neo-AI's MCP Protocol with the Neo backend.
    Handles routing of commands to appropriate MCP protocol handlers.
    Falls back to direct subprocess execution if the full MCP chain is unavailable.
    """

    def __init__(self, auto_approve: bool = False, log_dir: str = None):
        self.auto_approve = auto_approve
        self.log_dir = log_dir
        self.command_history: List[Dict[str, Any]] = []

        # MCP tag pattern: <mcp:protocol>command</mcp:protocol>
        self._mcp_pattern = re.compile(r'<mcp:(\w+)>([\s\S]*?)</mcp:\1>', re.DOTALL)

        logger.info(f"MCPBridge initialized (auto_approve={auto_approve}, full_mcp={_MCP_FULL})")

    def process_command(self, command: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a command through MCP protocol system.

        Args:
            command: Command text (may contain MCP tags like <mcp:terminal>ls</mcp:terminal>)
            context: Optional context dict with metadata

        Returns:
            Dict with 'success', 'output', 'protocol_used', 'metadata'
        """
        try:
            # Parse MCP tags from command text
            matches = self._mcp_pattern.findall(command)

            if not matches:
                # No MCP protocol found — treat as raw text
                return {
                    'success': True,
                    'output': command,
                    'protocol_used': None,
                    'message': 'No MCP protocol detected'
                }

            # Process each MCP tag
            all_outputs = []
            last_protocol = None

            for protocol, cmd_content in matches:
                protocol = protocol.lower().strip()
                cmd_content = cmd_content.strip()
                last_protocol = protocol

                logger.info(f"MCP Command: protocol={protocol}, cmd={cmd_content[:80]}...")

                result = self._execute_protocol(protocol, cmd_content)

                # Log to history
                self.command_history.append({
                    'protocol': protocol,
                    'command': cmd_content,
                    'result': str(result.get('output', ''))[:2000],
                    'success': result.get('success', False)
                })

                all_outputs.append(result.get('output', ''))

            combined = "\n".join(all_outputs)
            return {
                'success': True,
                'output': combined,
                'protocol_used': last_protocol,
                'approved': True,
                'metadata': {}
            }

        except Exception as e:
            logger.error(f"Error processing MCP command: {e}", exc_info=True)
            return {
                'success': False,
                'output': f"Error: {e}",
                'protocol_used': None,
                'error': str(e)
            }

    def _execute_protocol(self, protocol: str, command: str) -> Dict[str, Any]:
        """
        Execute a command for a given protocol. Uses the full MCP handler
        chain if available, otherwise falls back to direct execution.
        """
        # Try full MCP handler chain first
        if _MCP_FULL and _mcp_instance:
            try:
                tag = f"<mcp:{protocol}>{command}</mcp:{protocol}>"
                results = _mcp_instance.process_response(
                    tag,
                    require_approval=not self.auto_approve,
                    auto_approve=self.auto_approve
                )
                if protocol in results:
                    r = results[protocol]
                    return {
                        'success': r.get('executed', r.get('success', False)),
                        'output': r.get('output', str(r)),
                    }
                elif 'error' in results:
                    return {'success': False, 'output': str(results['error'])}
                else:
                    return {'success': True, 'output': str(results)}
            except Exception as e:
                logger.warning(f"MCP handler chain failed for {protocol}: {e}")
                # Fall through to direct execution

        # Direct execution fallback
        return self._direct_execute(protocol, command)

    def _direct_execute(self, protocol: str, command: str) -> Dict[str, Any]:
        """
        Direct execution fallback when MCP handler chain is unavailable.
        Supports: terminal, files, analyze, network, security.
        """
        try:
            if protocol == 'terminal':
                return self._exec_terminal(command)
            elif protocol == 'files':
                return self._exec_files(command)
            elif protocol == 'analyze':
                return self._exec_analyze(command)
            elif protocol == 'network':
                return self._exec_network(command)
            elif protocol == 'security':
                return self._exec_security(command)
            else:
                # Unknown protocol — try as shell command
                return self._exec_terminal(command)
        except Exception as e:
            return {'success': False, 'output': f"Direct execution error: {e}"}

    def _exec_terminal(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """Execute a shell command directly."""
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=timeout
            )
            output = result.stdout
            if result.stderr:
                output += f"\n[stderr] {result.stderr}"
            return {
                'success': result.returncode == 0,
                'output': output.strip()[:8000]
            }
        except subprocess.TimeoutExpired:
            return {'success': False, 'output': f"Command timed out after {timeout}s"}
        except Exception as e:
            return {'success': False, 'output': str(e)}

    def _exec_files(self, command: str) -> Dict[str, Any]:
        """Handle file operations: read:path, write:path:content, list:path"""
        parts = command.split(":", 2)
        op = parts[0].strip().lower()
        path = parts[1].strip() if len(parts) > 1 else ""

        try:
            if op == 'read':
                from pathlib import Path
                content = Path(path).read_text()
                return {'success': True, 'output': content[:8000]}
            elif op == 'write':
                content = parts[2] if len(parts) > 2 else ""
                from pathlib import Path
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                Path(path).write_text(content)
                return {'success': True, 'output': f"Written {len(content)} bytes to {path}"}
            elif op == 'list':
                import os
                entries = os.listdir(path or ".")
                return {'success': True, 'output': "\n".join(entries[:200])}
            elif op == 'append':
                content = parts[2] if len(parts) > 2 else ""
                with open(path, 'a') as f:
                    f.write(content)
                return {'success': True, 'output': f"Appended {len(content)} bytes to {path}"}
            else:
                return {'success': False, 'output': f"Unknown file operation: {op}"}
        except Exception as e:
            return {'success': False, 'output': f"File operation error: {e}"}

    def _exec_analyze(self, command: str) -> Dict[str, Any]:
        """Run system analysis commands."""
        cmd = command.strip().lower()
        shell_cmds = {
            'full': "echo '=== CPU ==='; lscpu | head -15; echo '=== MEM ==='; free -h; echo '=== DISK ==='; df -h /; echo '=== NET ==='; ip -br addr; echo '=== LOAD ==='; uptime",
            'quick': "uptime; free -h; df -h /",
            'cpu': "lscpu; mpstat 2>/dev/null || cat /proc/stat | head -5",
            'memory': "free -h; cat /proc/meminfo | head -10",
            'disk': "df -h; lsblk 2>/dev/null",
            'network': "ip -br addr; ss -tlnp 2>/dev/null | head -20",
            'services': "systemctl list-units --type=service --state=running 2>/dev/null | head -30",
        }
        actual_cmd = shell_cmds.get(cmd, cmd)
        return self._exec_terminal(actual_cmd)

    def _exec_network(self, command: str) -> Dict[str, Any]:
        """Run network operations: ping:target, dns:domain, scan, trace:target"""
        parts = command.split(":", 1)
        op = parts[0].strip().lower()
        target = parts[1].strip() if len(parts) > 1 else ""

        cmd_map = {
            'ping': f"ping -c 4 {target}",
            'dns': f"dig {target} +short 2>/dev/null || nslookup {target}",
            'trace': f"traceroute -m 15 {target} 2>/dev/null || tracepath {target}",
            'whois': f"whois {target} 2>/dev/null | head -40",
            'scan': "ss -tlnp 2>/dev/null || netstat -tlnp 2>/dev/null",
        }
        actual = cmd_map.get(op, command)
        return self._exec_terminal(actual, timeout=30)

    def _exec_security(self, command: str) -> Dict[str, Any]:
        """Run security checks."""
        cmd = command.strip().lower()
        checks = {
            'full': (
                "echo '=== OPEN PORTS ==='; ss -tlnp 2>/dev/null | head -20; "
                "echo '=== USERS ==='; who; "
                "echo '=== FAILED LOGINS ==='; lastb 2>/dev/null | head -10 || echo 'N/A'; "
                "echo '=== FIREWALL ==='; iptables -L -n 2>/dev/null | head -20 || ufw status 2>/dev/null; "
                "echo '=== SUID FILES ==='; find / -perm -4000 -type f 2>/dev/null | head -15"
            ),
            'users': "cat /etc/passwd | grep -v nologin | grep -v false; who; last | head -10",
            'ports': "ss -tlnp 2>/dev/null || netstat -tlnp 2>/dev/null",
            'firewall': "iptables -L -n 2>/dev/null || ufw status verbose 2>/dev/null",
            'vulnerabilities': "apt list --upgradable 2>/dev/null | head -20; echo '---'; lynis audit system --quick 2>/dev/null | tail -20 || echo 'lynis not installed'",
        }
        actual = checks.get(cmd, cmd)
        return self._exec_terminal(actual, timeout=60)

    # ── Convenience methods ──────────────────────────────────

    def analyze_system(self, analysis_type: str = 'full') -> Dict[str, Any]:
        result = self._exec_analyze(analysis_type)
        return {'success': result['success'], 'analysis': result['output'], 'type': analysis_type}

    def file_operation(self, operation: str, path: str, content: str = None) -> Dict[str, Any]:
        cmd = f"{operation}:{path}" + (f":{content}" if content else "")
        return self._exec_files(cmd)

    def network_operation(self, operation: str, target: str = None) -> Dict[str, Any]:
        cmd = f"{operation}:{target}" if target else operation
        return self._exec_network(cmd)

    def security_check(self, check_type: str = 'full') -> Dict[str, Any]:
        return self._exec_security(check_type)

    def terminal_command(self, cmd: str, timeout: int = 30) -> Dict[str, Any]:
        return self._exec_terminal(cmd, timeout=timeout)

    def get_available_protocols(self) -> list:
        return ['terminal', 'files', 'analyze', 'network', 'security']

    def get_command_history(self, limit: int = 50) -> list:
        return self.command_history[-limit:]

    def toggle_auto_approve(self, enabled: bool):
        self.auto_approve = enabled
        logger.info(f"Auto-approve set to {enabled}")


# ── Global singleton ─────────────────────────────────────
_mcp_bridge_instance = None


def get_mcp_bridge(auto_approve: bool = False, log_dir: str = None) -> MCPBridge:
    """Get or create global MCPBridge instance"""
    global _mcp_bridge_instance
    if _mcp_bridge_instance is None:
        _mcp_bridge_instance = MCPBridge(auto_approve=auto_approve, log_dir=log_dir)
    return _mcp_bridge_instance
