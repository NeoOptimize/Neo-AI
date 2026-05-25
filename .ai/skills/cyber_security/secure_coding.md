---
id: cyber.secure_coding
title: Secure Coding Baseline
tags: [security, secure-coding, owasp, auth, validation]
mcp_tools: [sast, dependency-check, terminal, test-runner]
---
# Secure Coding Baseline

Use for application code that touches user input, auth, network, files, or secrets.

## Checklist
- Validate input at trust boundaries.
- Enforce authorization server-side.
- Use parameterized queries and structured parsers.
- Keep secrets in env/vault, never source code.
- Return safe errors to users and detailed errors only to protected logs.
- Add tests for rejected/unauthorized cases.
