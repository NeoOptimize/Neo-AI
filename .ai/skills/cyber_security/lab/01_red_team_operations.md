---
id: lab.zenthralix.red_team
title: ZENTHRALIX-LAB Red Team Operations
tags: [zenthralix-lab, red-team, kali, dvwa, metasploitable, authorized-only]
mcp_tools: [labctl, ssh, pentest, nmap, report-writer]
---
# ZENTHRALIX-LAB Red Team Operations

Use for authorized training activity inside the lab.

## Workflow
1. Verify lab mode and target reachability.
2. Confirm target is in the allowed RED/GREY/TARGET scope.
3. Start with non-destructive recon.
4. Save scan output and findings.
5. Do not attack BLUE, MGMT, STORE, DEV, or ANALYSIS zones unless a written exercise scope says so.

## Default Safe Commands
- `labctl status`
- `labctl validate`
- `nmap -sn <target>`
- `nmap -Pn -T3 -F <target>`

Use secrets from vault/env only; never hard-code lab credentials.
