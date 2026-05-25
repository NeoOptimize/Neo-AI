---
id: lab.zenthralix.zone_isolation
title: ZENTHRALIX-LAB Labctl and Zone Isolation
tags: [zenthralix-lab, labctl, isolation, zones, network]
mcp_tools: [labctl, virsh, firewall]
---
# Labctl and Zone Isolation

Use before starting, stopping, routing, or scanning across zones.

## Preferred Commands
- `labctl status`
- `labctl mode pentest`
- `labctl mode soc`
- `labctl mode malware`
- `labctl validate`
- `labctl stop`

## Guardrails
- ANALYSIS is air-gapped.
- MGMT must not be reachable from attack zones.
- RED activity is limited to exercise targets.
- Any cross-zone access requires validation and explicit scope.
