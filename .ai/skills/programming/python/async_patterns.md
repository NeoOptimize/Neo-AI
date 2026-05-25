---
id: programming.python.async_patterns
title: Python Async Patterns
tags: [python, asyncio, async, concurrency]
mcp_tools: [filesystem, terminal, pytest]
---
# Python Async Patterns

Use for asyncio, async web servers, workers, and concurrent IO.

## Rules
- Await async calls; do not block the event loop with CPU or synchronous IO.
- Use timeouts for network and subprocess boundaries.
- Use `asyncio.TaskGroup` or structured cancellation where available.
- Keep shared mutable state behind queues, locks, or single-owner tasks.
- Test cancellation and timeout behavior when touching worker loops.
