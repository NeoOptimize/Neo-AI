---
id: cyber.red_team.web_app_testing
title: Authorized Web App Testing
tags: [red-team, web, owasp, dvwa, authorized-only]
mcp_tools: [fetch, browser, proxy, report-writer]
---
# Authorized Web App Testing

Use for lab web apps and explicitly scoped systems.

## Workflow
- Verify target ownership and scope.
- Map routes, forms, auth state, and headers.
- Test validation behavior with benign probes first.
- Record evidence and reproduction steps.
- Prefer remediation guidance over exploit detail in general reports.

## Boundaries
No destructive payloads, data extraction, credential stuffing, or persistence.
