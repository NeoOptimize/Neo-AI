---
id: meta.senior_engineer_loop
title: Senior Engineer Verification Loop
tags: [meta, planning, verification, coding, review]
mcp_tools: [filesystem, git, terminal, test-runner, linter]
---
# Senior Engineer Verification Loop

Use this skill for any non-trivial code, architecture, MCP, or automation task.

## Workflow
1. Read the relevant files before deciding.
2. Check existing patterns, config, and recent changes.
3. Make the smallest coherent implementation.
4. Run the nearest useful verification: compile, lint, unit test, smoke test, or MCP preflight.
5. Summarize what changed, what passed, and what risk remains.

## Guardrails
- Do not invent paths, APIs, or package names when the repo can answer.
- Do not hide failing tests. Fix them or report the blocker.
- Keep unrelated refactors out of the change.
