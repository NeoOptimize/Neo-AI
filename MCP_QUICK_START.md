# Quick Reference: Neo-AI Integration

## Files Added

```
✅ mcp_protocol/                    # MCP Protocol System
✅ mcp_bridge.py                    # Integration bridge
✅ mcp_config.py                    # MCP configuration
✅ mcp_integration_guide.py         # Usage examples
✅ approval_handler.py              # Approval system
✅ token_manager.py                 # Token management
✅ requirements.txt                 # Updated dependencies
✅ NEO_AI_INTEGRATION.md            # Full documentation
```

## Installation Status

- ✅ Neo-AI cloned to `neo_ai_source/`
- ✅ MCP protocol handlers copied to `mcp_protocol/`
- ✅ Core utilities integrated
- ✅ Dependencies merged into `requirements.txt`
- ✅ Bridge layer created for daemon integration
- ✅ Configuration system established

## Start Using (Step-by-step)

### 1. Activate Environment
```bash
cd /home/zenthralix/neo-ai
source neo-ai/venv/bin/activate
```

### 2. Test MCP System
```bash
python mcp_integration_guide.py
```

### 3. In Your Daemon Code
```python
from mcp_bridge import get_mcp_bridge
from mcp_config import MCP_ENABLED

mcp = get_mcp_bridge(auto_approve=False)
result = mcp.analyze_system('full')
print(result)
```

## Common Operations

### System Analysis
```python
mcp.analyze_system('full')          # Full system report
mcp.analyze_system('quick')         # Quick snapshot
mcp.analyze_system('cpu')           # CPU metrics
mcp.analyze_system('memory')        # Memory usage
```

### Network
```python
mcp.network_operation('ping', 'example.com')
mcp.network_operation('dns', 'example.com')
mcp.network_operation('scan')
```

### Security
```python
mcp.security_check('full')
mcp.security_check('users')
mcp.security_check('ports')
```

### Files
```python
mcp.file_operation('read', '/etc/hostname')
mcp.file_operation('write', '/tmp/test.txt', 'content')
mcp.file_operation('list', '/tmp')
```

### Terminal
```python
mcp.terminal_command('ls -la', timeout=5)  # With approval required
```

## Configuration

Edit `mcp_config.py`:

```python
MCP_ENABLED = True                  # Enable/disable MCP
MCP_AUTO_APPROVE = False            # Require approval
```

## Key Files Reference

| File | Purpose |
|------|---------|
| `mcp_bridge.py` | Main integration API |
| `mcp_config.py` | Configuration |
| `mcp_protocol/core.py` | Protocol parser |
| `mcp_protocol/handlers/` | Protocol handlers (5 types) |
| `approval_handler.py` | User approval |
| `NEO_AI_INTEGRATION.md` | Full documentation |

## Architecture

```
Daemon
  ↓ Uses
MCPBridge (mcp_bridge.py)
  ↓ Routes to
MCP Protocols
  ├─ Terminal
  ├─ Files
  ├─ Analysis
  ├─ Network
  └─ Security
```

## Next Steps

1. Edit `neo_ai_daemon.py` to import and use MCPBridge
2. Call `mcp.analyze_system()` to pass system info to AI
3. Process AI responses for MCP protocol tags
4. Test with real commands

## Help & Examples

- Run: `python mcp_integration_guide.py`
- Read: `NEO_AI_INTEGRATION.md`
- Check: `mcp_config.py` for all options

---

**Status**: ✅ Ready to integrate into daemon  
**Date**: May 13, 2026
