---
id: cyber.blue_team.threat_hunting
title: Threat Hunting
tags: [blue-team, threat-hunting, sigma, yara, logs]
mcp_tools: [wazuh, elastic, osquery, sigma, yara]
---
# Threat Hunting

Use for hypothesis-driven searches across logs and endpoints.

## Pattern
- State the hypothesis.
- Identify data sources and fields.
- Query a narrow time window first.
- Expand only when evidence supports it.
- Convert repeatable detections into Sigma/YARA/osquery where appropriate.
