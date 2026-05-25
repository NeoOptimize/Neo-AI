---
id: swe.ci_cd_pipeline
title: CI/CD Pipeline
tags: [ci, cd, github-actions, release, automation]
mcp_tools: [git, terminal, docker, test-runner]
---
# CI/CD Pipeline

Use for build, release, deployment, or workflow automation.

## Checklist
- Keep jobs reproducible and non-interactive.
- Pin major tool versions where feasible.
- Cache only deterministic dependency directories.
- Run lint/test/security checks before publish/deploy.
- Never echo secrets; use the platform secret store.
