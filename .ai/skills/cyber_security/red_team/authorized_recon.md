---
id: cyber.red_team.authorized_recon
title: Authorized Reconnaissance
tags: [red-team, pentest, recon, nmap, authorized-only]
mcp_tools: [pentest, nmap, terminal, report-writer]
---
# Authorized Reconnaissance

Use only for owned lab systems, private ranges, or explicitly authorized external targets.

## Workflow
1. Confirm scope and target authorization.
2. Run non-destructive preflight.
3. Start with low-noise discovery: ping or quick scan.
4. Escalate to service enumeration only when needed.
5. Save a report with target, timestamp, mode, and raw output.

## Do Not
- Do not scan internet targets without explicit authorization.
- Do not run exploit modules, credential attacks, persistence, or lateral movement.
- Do not bypass network isolation rules.
