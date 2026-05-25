# Neo Local Operatorz

`neo_ai.py` is the local-only **Neural Execute operator** entrypoint for this
workspace. It does not require OpenAI, Gemini, Ollama, or another hosted model.

## Run

```bash
./launch-neo-local.sh
```

Quick check:

```bash
./launch-neo-local.sh --self-test
```

## Useful Commands

```text
chat open visual studio code
chat disk status
chat list processes
chat note: remember to review the Neo config
tool pentest localhost quick
pending
approve <id>
reject <id>
results
```

## Pentest Scope

Pentest actions are limited to non-destructive reconnaissance:

- `ping`
- `quick`
- `top`
- `service`
- HTTP header checks

Localhost and private RFC1918/link-local targets are allowed by default. External
or unresolved targets must be explicitly marked as authorized first:

```text
authorize example.com owned-lab-target
tool pentest example.com quick
pending
approve <id>
```

Reports are written to `reports/pentest/`.

## MCP Tags

The integrated MCP protocol also supports:

```xml
<mcp:pentest>preflight:localhost</mcp:pentest>
<mcp:pentest>scan:localhost:quick</mcp:pentest>
<mcp:pentest>headers:localhost</mcp:pentest>
```

The legacy `<mcp:redteam>nmap:...</mcp:redteam>` route now uses the same safe
scan wrapper.

## Skill Library

Project skills live in `.ai/skills/` and are routed by:

```bash
python .ai/scripts/skill_router.py "pentest lab dvwa"
python .ai/scripts/skill_router.py "python fastapi secure coding"
```

Generate parameterized stubs:

```bash
python .ai/scripts/generate_skill_library.py --limit 20
```

VS Code/Copilot/Cursor style rules are in `.cursorrules`,
`.github/copilot-instructions.md`, and `.ai/rules/neo-agent-rules.md`.

The minimal MCP stdio server is `neo_mcp_server.py`; VS Code starter config is
`.vscode/mcp.json`.
