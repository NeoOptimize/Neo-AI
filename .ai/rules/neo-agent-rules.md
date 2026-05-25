# Neo Agent Rules

Use these rules in VS Code, Antigravity, Continue.dev, Cursor, Copilot, or any
agent that can read project context.

## Dynamic Skill Loading
Before non-trivial work, route the task:

```bash
python .ai/scripts/skill_router.py "<task text>"
```

Load the top matching skill files from `.ai/skills/` and follow their workflow.

## Required Loop
1. Inspect existing files and configuration.
2. Check git status or equivalent change state.
3. Plan only as much as needed.
4. Edit using existing project patterns.
5. Run the nearest verification.
6. Summarize changes, checks, and residual risk.

## MCP Tool Priorities
- Development: filesystem, git, terminal, test runner, linter.
- VS Code: coding protocol, `code` CLI, project files.
- Pentest: `pentest` protocol only, authorized targets only.
- Lab: lab overview skill, `labctl status`, `labctl validate`, then scoped operation.

## Safety
- Never store API keys, passwords, cookies, or private keys in source files.
- Never print secrets in logs or reports.
- Destructive, GUI, keyboard, scan, and VM lifecycle actions require approval.
- Cyber activity is limited to owned lab systems, private ranges, or explicitly authorized targets.
