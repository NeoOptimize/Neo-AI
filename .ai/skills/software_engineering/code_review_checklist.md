---
id: swe.code_review_checklist
title: Code Review Checklist
tags: [review, bugs, regressions, maintainability]
mcp_tools: [filesystem, git, tests, linter]
---
# Code Review Checklist

Use when reviewing code or doing a final pass.

## Findings First
- Behavioral regression
- Security or privacy issue
- Data loss or destructive action risk
- Missing validation or error handling
- Race condition or resource leak
- Missing focused test for changed behavior

Prefer file and line references. Keep summaries secondary.
