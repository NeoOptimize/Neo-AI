---
id: programming.python.secure_python
title: Secure Python
tags: [python, security, secure-coding, subprocess, secrets]
mcp_tools: [filesystem, bandit, pip-audit, terminal]
---
# Secure Python

Use when code handles commands, files, secrets, network input, auth, or user data.

## Checklist
- Avoid `shell=True`; if required, quote carefully and require approval.
- Normalize and bound file paths before write/delete operations.
- Do not log credentials, tokens, cookies, private keys, or raw secrets.
- Use allowlists for commands and target scopes.
- Run a focused static check when security-sensitive code changes.
