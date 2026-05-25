---
id: programming.python.project_workflow
title: Python Project Workflow
tags: [python, coding, testing, packaging]
mcp_tools: [filesystem, git, terminal, pytest, pip]
---
# Python Project Workflow

Use for Python changes.

## Steps
1. Detect the active environment: `venv`, `pyproject.toml`, `requirements*.txt`, or setup files.
2. Read local imports and nearby tests before editing.
3. Prefer standard library and existing helpers.
4. Run `python -m py_compile` for touched Python files when no test is obvious.
5. Run focused tests when present.

## Pitfalls
- Do not mix system Python and project virtualenv.
- Do not add dependencies when a small local helper is enough.
- Do not write secrets to source files.
