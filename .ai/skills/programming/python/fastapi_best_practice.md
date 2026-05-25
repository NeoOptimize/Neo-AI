---
id: programming.python.fastapi_best_practice
title: FastAPI Best Practice
tags: [python, fastapi, api, backend, security]
mcp_tools: [filesystem, terminal, pytest, openapi]
---
# FastAPI Best Practice

Use for FastAPI route, dependency, schema, or service work.

## Checklist
- Keep request/response models explicit with Pydantic.
- Put business logic outside route functions when it grows.
- Validate auth, permissions, input bounds, and error shape.
- Use dependency injection for DB/session/config.
- Add or update endpoint tests and check generated OpenAPI if behavior changes.
