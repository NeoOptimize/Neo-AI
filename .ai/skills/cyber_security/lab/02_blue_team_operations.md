---
id: lab.zenthralix.blue_team
title: ZENTHRALIX-LAB Blue Team Operations
tags: [zenthralix-lab, blue-team, wazuh, thehive, soc]
mcp_tools: [labctl, wazuh, thehive, ssh, osquery]
---
# ZENTHRALIX-LAB Blue Team Operations

Use for SOC monitoring, alert triage, and case handling.

## Workflow
1. Verify SOC mode and service health.
2. Pull alerts from Wazuh or local logs.
3. Correlate process, user, network, and file evidence.
4. Create or update a TheHive case if configured.
5. Recommend containment only after evidence is preserved.

Secrets must come from `${SECRET:...}` references or local vault config.
