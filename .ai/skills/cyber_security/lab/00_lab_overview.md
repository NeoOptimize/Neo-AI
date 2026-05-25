---
id: lab.zenthralix.overview
title: ZENTHRALIX-LAB Core Context
tags: [zenthralix-lab, lab, virtualization, zones]
mcp_tools: [labctl, virsh, ssh, pentest]
---
# ZENTHRALIX-LAB Core Context

Use before operating the Zenthralix lab.

## Rules
- Load this before red team, blue team, malware, VM, or zone work.
- Treat the lab master reference as authoritative.
- Keep credentials out of prompts, logs, reports, and source files.
- Use secret references such as `${SECRET:WAZUH_ADMIN_PASSWORD}`.
- Use `labctl` for mode changes when available.
- Validate isolation before cross-zone work.

## References
- `ZENTHRALIX_LAB_COMPLETE_GUIDE.md`
- `ZENTHRALIX_LAB_COMPLETE_GUIDE.md` should be read selectively with search, not pasted wholesale.
