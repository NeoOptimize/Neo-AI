---
id: swe.dependency_hygiene
title: Dependency Hygiene
tags: [dependencies, package, npm, pip, cargo, security]
mcp_tools: [pip, npm, cargo, git, terminal]
---
# Dependency Hygiene

Use when adding, upgrading, or auditing dependencies.

## Rules
- Prefer existing dependencies.
- Verify package name, license, maintenance, and compatibility.
- Keep lockfiles consistent with manifests.
- Run the project's dependency audit tool when available.
- Avoid pulling a large framework for a small helper.
