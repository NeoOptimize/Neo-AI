---
id: neo.asi_context
title: Neo ASI Runtime Context
tags: [neo, asi, orchestration, runtime-context]
mcp_tools: [filesystem, terminal, test-runner]
---
# Neo ASI Runtime Context

Use this skill when Neo needs its Zenthralix-Lab ASI operating context.

## Runtime Source
- ASI context file: `/home/zenthralix/Documents/ASI NEO`
- Loader: `neo-core/neo_context.py`
- Status endpoint: `GET /api/neo/context`

## Workflow
1. Keep the large ASI document outside the default prompt.
2. Inject a bounded runtime snippet through `apply_neo_context`.
3. Keep runtime injection bounded to avoid exhausting CPU and RAM.
4. Verify `neo_context.enabled = true` and `neo_context.available.asi = true` before release.

## Configuration
- `NEO_ASI_CONTEXT` overrides the context file path.
- `NEO_CONTEXT_CHARS` controls snippet size, default `1600`.
- `NEO_ASI_CONTEXT_ENABLED=0` disables runtime injection.
