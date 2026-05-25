---
id: meta.self_critique
title: Self Critique Before Final Output
tags: [meta, review, quality, safety]
mcp_tools: [terminal, linter, test-runner]
---
# Self Critique

Use before finalizing an answer or patch.

## Checklist
- Requirement matched: the newest user request is the one being answered.
- Evidence: outputs came from tools or explicit source files, not guesses.
- Edge cases: missing config, unavailable dependency, permissions, network, and rollback path considered.
- Security: no secrets printed, no unauthorized target touched, destructive actions gated.
- Verification: run a relevant check or state why it was not possible.
