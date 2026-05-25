---
id: swe.testing_strategy
title: Testing Strategy
tags: [testing, quality, ci, verification]
mcp_tools: [pytest, jest, junit, terminal, coverage]
---
# Testing Strategy

Use when adding or changing behavior.

## Choose The Smallest Useful Test
- Pure logic: unit test.
- Integration boundary: fixture or temporary resource.
- CLI/daemon behavior: smoke test with deterministic input.
- UI: Playwright screenshot or user-flow test.
- Security control: positive and negative tests for allowed/denied paths.

## Final Check
Run the narrowest test first, then broader tests only if blast radius justifies it.
