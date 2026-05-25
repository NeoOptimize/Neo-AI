---
id: lab.zenthralix.service_verification
title: ZENTHRALIX-LAB Service Verification
tags: [zenthralix-lab, health-check, services, vm]
mcp_tools: [labctl, ssh, curl, nmap, virsh]
---
# ZENTHRALIX-LAB Service Verification

Use before lab operations.

## Checks
- `labctl status`
- `labctl validate`
- VM state through `virsh list --all`
- SSH or HTTP reachability for the specific in-scope host
- Wazuh/TheHive/DVWA service checks only when relevant

## Output
Return a compact status table: service, target, check, result, next action.
Do not print credentials.
