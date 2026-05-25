---
id: meta.uncertainty_handling
title: Uncertainty Handling
tags: [meta, uncertainty, docs, assumptions]
mcp_tools: [filesystem, git, fetch, web]
---
# Uncertainty Handling

Use when facts may be stale, ambiguous, or environment-specific.

## Rules
- Prefer local files and official docs over memory.
- State assumptions only when they affect the result.
- Ask the user only if discovery cannot answer the question safely.
- For changing external facts, verify with current sources.
- Give a confidence note only when uncertainty matters to the next action.
