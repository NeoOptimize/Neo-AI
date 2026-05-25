---
id: ml.mlflow_deployment
title: MLflow Deployment
tags: [machine-learning, mlflow, deployment, registry]
mcp_tools: [mlflow, docker, terminal]
---
# MLflow Deployment

Use for experiment tracking, model registry, and deployment packaging.

## Workflow
1. Log params, metrics, artifacts, and model signature.
2. Register only evaluated models.
3. Package inference dependencies with pinned versions.
4. Add a smoke test for prediction input/output shape.
5. Keep rollback metadata.
